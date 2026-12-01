"""Synthetic local native FFmpeg integration; no network, provider or user media."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from tools.common import ROOT,atomic_json,digest,read_json
from tools.adapters import media
from tools.workflows.music.core import initialize,sync_manifest,from_legacy
from tools.workflows.music.render import render
from tools.workflows.music.quality import package
from tools.workflows.music.mix import mix_clips


class MusicNativeIntegration(unittest.TestCase):
    def test_timeline_audio_mix_ducks_voice_and_reuses_checksum_cache(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as folder:
            p=initialize('audio-mix-fixture',base=Path(folder),duration_us=1_000_000)
            assets=[]
            for ident,frequency in [('music-tone',440),('voice-tone',880)]:
                path=p.root/f'input/{ident}.wav'
                media.command('ffmpeg',['-nostdin','-n','-f','lavfi','-i',f'sine=frequency={frequency}:sample_rate=48000:duration=1',path])
                assets.append({'id':ident,'path':path.relative_to(p.root).as_posix(),'sha256':digest(path),
                    'provenance':'synthetic test fixture','license':'test-owned','permission':'fixture','restrictions':[]})
            atomic_json(p.root/'assets.json',{'schema_version':'1.0','assets':assets})
            config=read_json(p.root/'music/music.json');config['rights']=[{'asset_id':a['id'],'permission':'fixture','destinations':['internal-test']} for a in assets]
            atomic_json(p.root/'music/music.json',config)
            clips=[{'asset_id':'music-tone','role':'music','start_us':0,'end_us':1_000_000,'source_start_us':0,'fade_in_us':100_000,'fade_out_us':100_000},
                {'asset_id':'voice-tone','role':'voice','start_us':200_000,'end_us':800_000,'source_start_us':100_000}]
            output,hit=mix_clips(p,clips,duration_us=1_000_000,destination='internal-test',duck_voice=True)
            self.assertFalse(hit);self.assertTrue(output.is_file())
            info=media.metadata(output);audio=next(s for s in info['streams'] if s['codec_type']=='audio')
            self.assertEqual(audio['sample_rate'],'48000');self.assertAlmostEqual(float(info['format']['duration']),1.0,places=3)
            media.command('ffmpeg',['-nostdin','-v','error','-xerror','-i',output,'-map','0:a','-f','null','-'])
            again,hit=mix_clips(p,clips,duration_us=1_000_000,destination='internal-test',duck_voice=True)
            self.assertTrue(hit);self.assertEqual(digest(again),digest(output))
            with self.assertRaises(ValueError):mix_clips(p,[{**clips[0],'role':'unknown'}],duration_us=1_000_000,destination='internal-test')

    def test_synthetic_native_output_and_approval_invalidation(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as folder:
            p=initialize('synthetic-music',base=Path(folder),duration_us=1_000_000)
            image=p.root/'input/image.png';Image.new('RGB',(1080,1920),(21,31,51)).save(image)
            image2=p.root/'input/image-two.png';Image.new('RGB',(1080,1920),(35,70,95)).save(image2)
            song=p.root/'input/tone.wav'
            media.command('ffmpeg',['-nostdin','-n','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=1',song])
            voice=p.root/'input/voice.wav'
            media.command('ffmpeg',['-nostdin','-n','-f','lavfi','-i','sine=frequency=880:sample_rate=48000:duration=1',voice])
            assets=[]
            for ident,path in [('image',image),('image-two',image2),('song',song),('voice',voice)]:
                assets.append({'id':ident,'path':path.relative_to(p.root).as_posix(),'sha256':digest(path),'provenance':'synthetic fixture','license':'test-owned','permission':'test fixture','restrictions':[]})
            atomic_json(p.root/'assets.json',{'schema_version':'1.0','assets':assets})
            music=read_json(p.root/'music/music.json');music['track']={'asset_id':'song','start_us':0,'end_us':1_000_000};music['rights']=[{'asset_id':x,'permission':'fixture','destinations':['internal-test']} for x in ('song','image','image-two','voice')];atomic_json(p.root/'music/music.json',music)
            lyric={'schema_version':'1.0','project_id':'synthetic-music','revision':1,'language':'vi','source':'input/fixture.txt','rights':{'permission':'fixture','destinations':['internal-test']},'segments':[{'id':'line','start_us':100_000,'end_us':900_000,'text':'Xin chào Việt Nam','timing_source':'manual','words':[]}]};atomic_json(p.root/'music/lyrics.json',lyric)
            base={'start_us':0,'end_us':1_000_000,'source_start_us':0,'speed_num':1,'speed_den':1,'dependencies':[],'params':{}}
            voice_clip={**base,'id':'voiceover','start_us':100_000,'end_us':900_000,'source_start_us':0,'source':'input/voice.wav','params':{'role':'voice','gain_db':-3}}
            shot_one={**base,'id':'visual-one','end_us':500_000,'source':'input/image.png','params':{'motion':'intentional-still','visual_style':'S03'}}
            shot_two={**base,'id':'visual-two','start_us':500_000,'source':'input/image-two.png','params':{'motion':'intentional-still','visual_style':'S04'}}
            value=read_json(p.root/'production/timeline.json');value['tracks']=[{'id':'video','kind':'video','elements':[shot_one,shot_two]},{'id':'audio','kind':'audio','elements':[{**base,'id':'music-audio','source':'input/tone.wav'}]},{'id':'voice','kind':'audio','elements':[voice_clip]},{'id':'text','kind':'text','elements':[{**base,'id':'line','start_us':100_000,'end_us':900_000,'params':{'text':'Xin chào Việt Nam'}}]}];atomic_json(p.root/'production/timeline.json',value)
            manifest=sync_manifest(p);self.assertEqual(manifest['duration_frames'],30)
            converted=from_legacy(manifest,p.root);self.assertEqual(converted['workflow'],'knowledge')
            self.assertEqual([x['end_us'] for x in converted['tracks'][0]['elements']],[500_000,1_000_000])
            p.transition('ANALYZING');p.transition('CREATIVE_REVIEW');p.approve('A','fixture-human');p.transition('STORYBOARD_REVIEW');p.approve('B','fixture-human');p.transition('PRODUCING')
            (p.root/'creative/storyboard.html').write_text('Synthetic fixture',encoding='utf8')
            output=render(p,destination='internal-test');self.assertEqual(output,render(p,destination='internal-test'))
            handoff=package(p,output.relative_to(p.root).as_posix())
            report=read_json(handoff/'handoff.json');self.assertTrue(report['technical_qa']['passed']);self.assertIsNone(report['technical_qa']['mqs'])
            self.assertTrue((handoff/'mix.wav').is_file());self.assertTrue((handoff/'captions.srt').is_file())
            p.transition('REVIEWING');p.approve('C','fixture-human',handoff.relative_to(p.root).as_posix());p.require_approval('C')
            handoff_path=handoff/'handoff.json';original_handoff=handoff_path.read_bytes();handoff_path.write_bytes(original_handoff+b' ')
            with self.assertRaises(ValueError):p.require_approval('C')
            handoff_path.write_bytes(original_handoff)
            original=image.read_bytes();image.write_bytes(b'tampered source')
            with self.assertRaises(ValueError):p.require_approval('A')
            image.write_bytes(original)
            (handoff/'video.mp4').write_bytes(b'tampered')
            with self.assertRaises(ValueError):p.require_approval('C')

    def test_native_center_keeps_smaller_video_unscaled(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as folder:
            p=initialize('native-center',base=Path(folder),duration_us=1_000_000)
            image=p.root/'input/canvas.png';Image.new('RGB',(1080,1920),(10,20,40)).save(image)
            video=p.root/'input/video.mp4';song=p.root/'input/tone.wav'
            media.command('ffmpeg',['-nostdin','-n','-f','lavfi','-i','color=red:s=720x1280:r=30:d=1','-c:v','libx264','-threads','1','-pix_fmt','yuv420p',video])
            media.command('ffmpeg',['-nostdin','-n','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=1',song])
            assets=[]
            for ident,path in [('canvas',image),('video-source',video),('song',song)]:
                assets.append({'id':ident,'path':path.relative_to(p.root).as_posix(),'sha256':digest(path),'provenance':'fixture','license':'test-owned','permission':'fixture','restrictions':[]})
            atomic_json(p.root/'assets.json',{'schema_version':'1.0','assets':assets})
            music=read_json(p.root/'music/music.json');music['track']={'asset_id':'song','start_us':0,'end_us':1_000_000};music['rights']=[{'asset_id':x,'permission':'fixture','destinations':['internal-test']} for x in ('song','video-source','canvas')];atomic_json(p.root/'music/music.json',music)
            lyric={'schema_version':'1.0','project_id':'native-center','revision':1,'language':'vi','source':'input/fixture.txt','rights':{'permission':'fixture','destinations':['internal-test']},'segments':[{'id':'line','start_us':100_000,'end_us':900_000,'text':'Xin chào','timing_source':'manual','words':[]}]};atomic_json(p.root/'music/lyrics.json',lyric)
            base={'start_us':0,'end_us':1_000_000,'source_start_us':0,'speed_num':1,'speed_den':1,'dependencies':[],'params':{}}
            value=read_json(p.root/'production/timeline.json');value['tracks']=[{'id':'video','kind':'video','elements':[{**base,'id':'visual','source':'input/video.mp4','params':{'motion':'source-motion','fit':'native-center','canvas_source':'input/canvas.png'}}]},{'id':'audio','kind':'audio','elements':[{**base,'id':'music-audio','source':'input/tone.wav'}]},{'id':'text','kind':'text','elements':[{**base,'id':'line','start_us':100_000,'end_us':900_000,'params':{'text':'Xin chào','bottom_margin_ratio':.24}}]}];atomic_json(p.root/'production/timeline.json',value);sync_manifest(p)
            p.transition('ANALYZING');p.transition('CREATIVE_REVIEW');p.approve('A','fixture-human');p.transition('STORYBOARD_REVIEW');p.approve('B','fixture-human');p.transition('PRODUCING')
            out=render(p,destination='internal-test');receipt=read_json(out.with_suffix('.render.json'))
            self.assertEqual(receipt['source_dimensions'],[720,1280]);self.assertFalse(receipt['source_scaled'])
            from io import BytesIO
            pixels=Image.open(BytesIO(media.command('ffmpeg',['-nostdin','-v','error','-ss','0.5','-i',out,'-frames:v','1','-f','image2pipe','-vcodec','png','pipe:1'],binary=True))).convert('RGB')
            self.assertGreater(pixels.getpixel((540,500))[0],150);self.assertLess(pixels.getpixel((30,500))[0],60)

    def test_other_music_modes_with_synthetic_native_fixture(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as folder:
            for mode in ('M03','M04','M05'):
                with self.subTest(mode=mode):
                    p=initialize('fixture-'+mode.lower(),mode=mode,base=Path(folder),duration_us=1_000_000)
                    image=p.root/'input/image.png';Image.new('RGB',(1080,1920),(20,30,50)).save(image);song=p.root/'input/tone.wav'
                    media.command('ffmpeg',['-nostdin','-n','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=1',song])
                    assets=[{'id':ident,'path':path.relative_to(p.root).as_posix(),'sha256':digest(path),'provenance':'fixture','license':'test-owned','permission':'fixture','restrictions':[]} for ident,path in [('image',image),('song',song)]]
                    atomic_json(p.root/'assets.json',{'schema_version':'1.0','assets':assets});config=read_json(p.root/'music/music.json');config['track']={'asset_id':'song','start_us':0,'end_us':1_000_000};config['rights']=[{'asset_id':ident,'permission':'fixture','destinations':['internal-test']} for ident in ('song','image')];atomic_json(p.root/'music/music.json',config)
                    base={'start_us':0,'end_us':1_000_000,'source_start_us':0,'speed_num':1,'speed_den':1,'dependencies':[],'params':{}}
                    value=read_json(p.root/'production/timeline.json');value['tracks']=[{'id':'video','kind':'video','elements':[{**base,'id':'visual','source':'input/image.png','params':{'motion':'intentional-still'}}]},{'id':'audio','kind':'audio','elements':[{**base,'id':'music-audio','source':'input/tone.wav'}]}]
                    if mode!='M03':
                        lyric=read_json(p.root/'music/lyrics.json');lyric['rights']={'permission':'fixture','destinations':['internal-test']};lyric['segments']=[{'id':'line','start_us':100_000,'end_us':900_000,'text':'Xin chào','timing_source':'manual','words':[]}];atomic_json(p.root/'music/lyrics.json',lyric)
                        value['tracks'].append({'id':'text','kind':'text','elements':[{**base,'id':'line','start_us':100_000,'end_us':900_000,'params':{'text':'Xin chào','typography':'T04' if mode=='M05' else 'T01'}}]})
                    if mode=='M04':value['tracks'].append({'id':'events','kind':'event','elements':[{**base,'id':'beat-one','start_us':100_000,'end_us':180_000,'params':{'event':'beat'}},{**base,'id':'beat-two','start_us':500_000,'end_us':580_000,'params':{'event':'beat'}}]})
                    atomic_json(p.root/'production/timeline.json',value);sync_manifest(p);p.transition('ANALYZING');p.transition('CREATIVE_REVIEW');p.approve('A','fixture-human');p.transition('STORYBOARD_REVIEW');p.approve('B','fixture-human');p.transition('PRODUCING')
                    out=render(p,destination='internal-test');self.assertEqual(read_json(out.with_suffix('.render.json'))['frames'],30)
