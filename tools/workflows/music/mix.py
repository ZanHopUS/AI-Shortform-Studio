"""Local, rights-checked Music audio mixing with immutable hash-addressed outputs."""
import hashlib
from pathlib import Path
from tools.common import atomic_json,canonical,digest,read_json,relative
from tools.adapters import media
from tools.workflows.music.analysis import require_rights


def music_filter(track,duration):
    fade_in=track.get('fade_in_us',0)/1_000_000;fade_out=track.get('fade_out_us',0)/1_000_000
    if fade_in<0 or fade_out<0 or fade_in+fade_out>duration:raise ValueError('Invalid music fade durations')
    parts=['volume=0.7']
    if fade_in:parts.append(f'afade=t=in:st=0:d={fade_in}')
    if fade_out:parts.append(f'afade=t=out:st={duration-fade_out}:d={fade_out}')
    return ','.join(parts)


def mix(project, *, destination, original_mode='mute', original_source=None):
    project.require_approval('B')
    if original_mode not in ('mute','keep','attenuate'):raise ValueError('Unknown original-audio mode')
    config=read_json(project.root/'music/music.json');track=config['track'];require_rights(project,track['asset_id'],destination)
    asset=next(x for x in read_json(project.root/'assets.json')['assets'] if x['id']==track['asset_id'])
    song=relative(project.root,asset['path'])
    if digest(song)!=asset['sha256']:raise ValueError('Song checksum mismatch')
    duration=(track['end_us']-track['start_us'])/1_000_000
    if duration<=0:raise ValueError('Invalid song excerpt')
    music_fx=music_filter(track,duration)
    original=relative(project.root,original_source) if original_source else None
    if original_mode!='mute' and not original:raise ValueError('Original audio path required')
    if original:
        ledger=read_json(project.root/'assets.json')['assets']
        evidence=next((x for x in ledger if x['path']==original_source),None)
        if not evidence or digest(original)!=evidence['sha256']:raise ValueError('Original audio not verified in asset ledger')
        require_rights(project,evidence['id'],destination)
    options={'track':track,'song_sha256':digest(song),'destination':destination,'original_mode':original_mode,
             'original_sha256':digest(original) if original else None,'ffmpeg':media.versions()['ffmpeg'],
             'implementation_sha256':digest(Path(__file__)),'sample_rate':48000}
    key=hashlib.sha256(canonical(options).encode()).hexdigest();out=project.root/'production/audio'/('music-'+key[:16]+'.wav');receipt=out.with_suffix('.json')
    if out.exists():
        if receipt.exists() and read_json(receipt).get('sha256')==digest(out):return out,True
        raise FileExistsError('Unverified audio output exists')
    args=['-nostdin','-n','-ss',track['start_us']/1_000_000,'-t',duration,'-i',song]
    if original_mode!='mute':
        args+=['-i',original]
        gain='1.0' if original_mode=='keep' else '0.2'
        args+=['-filter_complex',f'[0:a]{music_fx}[m];[1:a]volume={gain},apad,atrim=0:{duration}[o];[m][o]amix=inputs=2:normalize=0,alimiter=limit=0.89,apad,atrim=0:{duration}[a]','-map','[a]']
    else:args+=['-af',f'{music_fx},alimiter=limit=0.89,apad,atrim=0:{duration}']
    args+=['-ar','48000','-ac','2','-c:a','pcm_s16le',out]
    media.command('ffmpeg',args)
    info=media.metadata(out);audio=next(s for s in info['streams'] if s['codec_type']=='audio')
    if abs(float(info['format']['duration'])-duration)>1/48000 or int(audio['sample_rate'])!=48000:
        raise ValueError('Audio sample duration mismatch; output preserved for inspection')
    atomic_json(receipt,{'key':key,'options':options,'sha256':digest(out),'duration_seconds':duration,'limitations':['Rights are user-provided evidence; listen before Gate C.']})
    return out,False
