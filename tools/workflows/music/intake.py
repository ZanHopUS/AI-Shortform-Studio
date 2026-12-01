"""Rights-scoped local intake and discovery handoff for Music projects."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit, urlencode

from tools.adapters import media
from tools.common import atomic_json, digest, read_json, relative
from tools.validators.contracts import validate


MEDIA_EXTENSIONS = {'.mp3', '.m4a', '.wav', '.flac', '.ogg', '.mp4', '.mov', '.webm',
                    '.mkv', '.png', '.jpg', '.jpeg', '.webp'}
STOCK_SOURCES = ('Pexels', 'Pixabay', 'Unsplash', 'Wikimedia Commons')


def public_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Use a public HTTPS source URL')
    return value


def discovery(title='', url='', idea='', media_description=''):
    if url:
        public_url(url)
    if not any((title, url, idea, media_description)):
        raise ValueError('Provide a song, source link, media description or creative brief')
    context = ' '.join(x for x in (title, idea, media_description) if x).strip()
    keywords = {'vi':f'{context} phong cảnh nhịp dựng video'.strip(),
                'en':f'{context} cinematic stock footage pacing'.strip()}
    return {'song_question':{'title':title, 'reference_url':url,
                             'verify':['artist', 'recording/version', 'official audio', 'license', 'timed subtitles']},
            'queries':{'song':f'{title or url} official artist recording license',
                       'subtitles':f'{title or url} official subtitles SRT VTT',
                       'pinterest':{lang:'https://www.pinterest.com/search/pins/?'+urlencode({'q':query})
                                    for lang,query in keywords.items()},
                       'stock':[f'{provider} {keywords["en"]}' for provider in STOCK_SOURCES],
                       'capcut':f'{context} short-form music, 15–35 seconds, clear typography'.strip()},
            'acquisition':{'pinterest':'reference only pending source license',
                           'ssspin':'browser handoff for authorized material; verify downloaded file',
                           'ytsave':'browser handoff only if both rights and download method allow it',
                           'preferred':'official creator / stock download followed by local ingest'}}


def rank_candidates(candidates, *, destination, aspect, minimum_seconds, keywords):
    """Compare research observations without converting a search result into rights evidence."""
    result = []
    words = set(keywords.casefold().split())
    for candidate in candidates:
        public_url(candidate['url'])
        tags = set(' '.join(candidate.get('tags', [])).casefold().split())
        eligible = bool(candidate.get('rights_evidence') and candidate.get('free_verified') is True
                        and destination in candidate.get('destinations', []))
        checks = {'keyword_matches':len(tags & words), 'aspect_match':candidate.get('aspect') == aspect,
                  'duration_match':candidate.get('seconds', 0) >= minimum_seconds,
                  'text_space_observed':candidate.get('text_space') is True}
        score = min(checks['keyword_matches'], 8) + 3*checks['aspect_match'] + 2*checks['duration_match'] + checks['text_space_observed']
        result.append({**candidate, 'eligible':eligible, 'score':score, 'fit':checks})
    return sorted(result, key=lambda item: (-item['eligible'], -item['score'], item['url']))


def ingest(project, source, *, author, license_name, permission, destinations, source_url=None,
           restrictions=(), kind=None):
    """Validate and copy an already authorized file. Never fetch a provider URL."""
    state = project.data()
    if state.get('workflow') != 'music':
        raise ValueError('Music project required')
    if any(a['revision'] == state['current_revision'] for a in state['approvals']):
        raise ValueError('Start a content revision before adding media after approval')
    if not all(isinstance(value, str) and value.strip() for value in (author, license_name, permission)):
        raise ValueError('Author, license and permission evidence are required')
    if not destinations or any(not isinstance(dest, str) or not dest.strip() for dest in destinations):
        raise ValueError('Explicit destination rights are required')
    if source_url:
        public_url(source_url)
    source = Path(source).resolve(strict=True)
    ext = source.suffix.lower()
    if ext not in MEDIA_EXTENSIONS or not source.is_file():
        raise ValueError('Unsupported local media file')
    checksum = digest(source)
    assets_path = project.root/'assets.json'
    music_path = project.root/'music/music.json'
    assets, music = read_json(assets_path), read_json(music_path)
    rights = {'asset_id':'asset-'+checksum[:24], 'permission':permission, 'destinations':sorted(set(destinations))}
    existing = next((entry for entry in assets['assets'] if entry['sha256'] == checksum), None)
    if existing:
        old = relative(project.root, existing['path'])
        if not old.is_file() or digest(old) != checksum:
            raise ValueError('Existing copy failed checksum validation')
        if not any(r['asset_id'] == existing['id'] and set(destinations) <= set(r['destinations'])
                   for r in music['rights']):
            raise ValueError('Duplicate bytes have a different approved destination scope')
        return {'asset':existing, 'cache_hit':True}
    info = media.metadata(source,count_frames=False)
    streams = [{key:stream[key] for key in ('codec_type','codec_name','width','height','avg_frame_rate','sample_rate')
                if key in stream} for stream in info['streams']]
    if not any(s['codec_type'] in ('audio','video') for s in streams):
        raise ValueError('File has no usable media stream')
    if kind and not any(stream['codec_type'] == kind for stream in streams):
        raise ValueError(f'File has no {kind} stream')
    provenance = author.strip() + (f' | {source_url}' if source_url else ' | local authorized source')
    path = f"input/{rights['asset_id']}{ext}"
    entry = {'id':rights['asset_id'], 'path':path, 'sha256':checksum, 'provenance':provenance,
             'license':license_name, 'permission':permission, 'restrictions':list(restrictions)}
    assets['assets'].append(entry)
    music['rights'].append(rights)
    validate('assets',assets)
    validate('music',music)
    target = relative(project.root,path)
    if not target.exists():
        with TemporaryDirectory(dir=target.parent) as folder:
            staged=Path(folder)/target.name
            shutil.copyfile(source,staged)
            if digest(staged)!=checksum:
                raise ValueError('Media changed while it was copied')
            staged.rename(target)
    if digest(target) != checksum:
        raise ValueError('Copied media failed checksum validation')
    meta = {'author':author, 'source_url':source_url, 'license':license_name, 'sha256':checksum,
            'duration_seconds':float(info['format'].get('duration', 0)), 'streams':streams,
            'bytes':target.stat().st_size}
    atomic_json(project.root/'analysis/ingest'/f"{entry['id']}.json",meta)
    atomic_json(assets_path,assets)
    atomic_json(music_path,music)
    project.checkpoint('music-ingest')
    return {'asset':entry,'metadata':meta,'cache_hit':False}
