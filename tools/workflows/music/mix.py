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


def mix_clips(project, clips, *, duration_us, destination, duck_voice=True, target_lufs=None):
    """Mix timeline audio clips to a cached WAV; every source is rights/hash checked.

    Clip fields: asset_id, role (music|voice|sfx), start_us, end_us,
    source_start_us, gain_db and optional fade_in_us/fade_out_us.
    """
    import math
    from pathlib import Path
    from tools.adapters import media
    if not clips or duration_us <= 0:
        raise ValueError('Audio timeline and positive duration required')
    if target_lufs is not None and (isinstance(target_lufs,bool) or not -30<=target_lufs<=-10):
        raise ValueError('Loudness target must be within -30 to -10 LUFS')
    ledger=read_json(project.root/'assets.json')['assets'];by_id={a['id']:a for a in ledger}
    normalized=[]
    for clip in clips:
        role=clip.get('role')
        if role not in ('music','voice','sfx','vocal','original','narration'):
            raise ValueError('Unknown timeline audio role')
        start,end=int(clip['start_us']),int(clip['end_us']);source_start=int(clip.get('source_start_us',0))
        fade_in=int(clip.get('fade_in_us',0));fade_out=int(clip.get('fade_out_us',0))
        gain=float(clip.get('gain_db',-3.1 if role=='music' else 0))
        if not 0<=start<end<=duration_us or source_start<0 or fade_in<0 or fade_out<0 or fade_in+fade_out>end-start:
            raise ValueError('Audio clip range, offset or fades are invalid')
        if not math.isfinite(gain) or not -60<=gain<=6:raise ValueError('Audio gain outside -60..6 dB')
        asset=by_id.get(clip['asset_id'])
        if not asset:raise ValueError('Audio asset missing from ledger')
        path=relative(project.root,asset['path'])
        if digest(path)!=asset['sha256']:raise ValueError('Audio source checksum mismatch')
        require_rights(project,asset['id'],destination)
        meta=media.metadata(path,count_frames=False);stream=next((s for s in meta['streams'] if s['codec_type']=='audio'),None)
        if not stream:raise ValueError('Timeline asset has no audio stream')
        source_duration=int(float(meta['format']['duration'])*1_000_000)
        if source_start+end-start>source_duration+1000:raise ValueError('Audio source interval exceeds media duration')
        normalized.append({**clip,'role':role,'start_us':start,'end_us':end,'source_start_us':source_start,
            'fade_in_us':fade_in,'fade_out_us':fade_out,'gain_db':gain,'path':asset['path'],
            'sha256':asset['sha256']})
    options={'clips':normalized,'duration_us':duration_us,'destination':destination,'duck_voice':bool(duck_voice),
        'target_lufs':target_lufs,
        'sample_rate':48000,'channels':2,'ffmpeg':media.versions()['ffmpeg'],'implementation_sha256':digest(Path(__file__))}
    key=hashlib.sha256(canonical(options).encode()).hexdigest();out=project.root/'production/audio'/f'timeline-mix-{key[:16]}.wav';receipt=out.with_suffix('.json')
    if out.exists():
        if receipt.exists() and read_json(receipt).get('key')==key and read_json(receipt).get('sha256')==digest(out):return out,True
        raise FileExistsError('Audio mix exists without a valid cache receipt; preserve it')
    args=['-nostdin','-n'];
    for clip in normalized:args+=['-i',relative(project.root,clip['path'])]
    from fractions import Fraction
    from tools.validators.timeline import round_half_up
    def samples(us):
        return round_half_up(Fraction(us*48000,1_000_000))
    filters=[];groups={'music':[],'voice':[],'sfx':[]}
    for i,clip in enumerate(normalized):
        count=samples(clip['end_us'])-samples(clip['start_us'])
        source_start=samples(clip['source_start_us'])
        delay=samples(clip['start_us']);gain=10**(clip['gain_db']/20)
        chain=(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,'
               f'atrim=start_sample={source_start}:end_sample={source_start+count},'
               f'asetpts=PTS-STARTPTS,volume={gain:.8f}')
        if clip['fade_in_us']:chain+=f",afade=t=in:st=0:d={clip['fade_in_us']/1e6:.6f}"
        if clip['fade_out_us']:chain+=f",afade=t=out:ss={max(0,count-samples(clip['fade_out_us']))}:ns={max(1,samples(clip['fade_out_us']))}"
        chain+=f',adelay={delay}S:all=1[c{i}]'
        filters.append(chain)
        group={'vocal':'voice','narration':'voice','original':'sfx'}.get(clip['role'],clip['role'])
        groups[group].append(f'[c{i}]')
    labels=[]
    for role,items in groups.items():
        if items:
            label='g_'+role;filters.append(''.join(items)+f'amix=inputs={len(items)}:duration=longest:normalize=0[{label}]');labels.append((role,label))
    by_role=dict(labels);combined=[]
    if 'music' in by_role and 'voice' in by_role and duck_voice:
        filters.append(f"[{by_role['voice']}]apad=whole_len={samples(duration_us)},asplit=2[voice_key][voice_mix]")
        filters.append(f"[{by_role['music']}][voice_key]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=250[ducked]")
        combined.append('[ducked]');combined.extend(f'[{label}]' for role,label in labels if role!='music' and role!='voice')
        combined.append('[voice_mix]')
    else:combined=[f'[{label}]' for _,label in labels]
    normalization=f',loudnorm=I={target_lufs:.2f}:TP=-1:LRA=11,aresample=48000' if target_lufs is not None else ''
    filters.append(''.join(combined)+f'amix=inputs={len(combined)}:duration=longest:normalize=0,alimiter=limit=0.95:level=0:latency=1{normalization},apad,atrim=end_sample={samples(duration_us)}[mix]')
    args+=['-filter_complex',';'.join(filters),'-map','[mix]','-ar','48000','-ac','2','-c:a','pcm_s16le',out]
    media.command('ffmpeg',args)
    meta=media.metadata(out);audio=next(s for s in meta['streams'] if s['codec_type']=='audio')
    if int(audio['sample_rate'])!=48000 or abs(float(meta['format']['duration'])-duration_us/1e6)>1/48000:
        raise ValueError('Mixed audio profile/duration mismatch; output preserved')
    atomic_json(receipt,{'key':key,'options':options,'sha256':digest(out),'duration_us':duration_us,
        'roles':sorted(set(c['role'] for c in normalized)),'duck_voice':bool(duck_voice),
        'limitations':['Mix is deterministic; listen and validate loudness before Gate C.']})
    return out,False
