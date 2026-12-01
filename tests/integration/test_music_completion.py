"""Local production contracts with real pinned FFmpeg and disposable test projects."""
import tempfile
from pathlib import Path
import unittest

from PIL import Image

from tools.adapters import media
from tools.common import ROOT, read_json
from tools.workflows.music import library
from tools.workflows.music.core import initialize
from tools.workflows.music.intake import ingest
from tools.workflows.music.production import advance, prepare
from tools.workflows.music.mix import mix_clips


class MusicCompletionIntegration(unittest.TestCase):
    def test_prepare_gates_render_resume_and_scene_cache(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as directory:
            root=Path(directory)
            project=initialize('resume-60',base=root,mode='M03',profile='1:1',fps=60,duration_us=600_000)
            song=root/'song.wav'
            media.command('ffmpeg',['-f','lavfi','-i','sine=frequency=440:duration=1',song])
            rights={'author':'test fixture generator','license_name':'test-owned','permission':'local test',
                    'destinations':['internal-test']}
            music=ingest(project,song,**rights)
            self.assertTrue(ingest(project,song,**rights)['cache_hit'])
            clips=[]
            for index,color in enumerate(('red','blue','green')):
                still=root/f'frame{index}.png'
                Image.new('RGB',(1080,1080),color).save(still)
                clips.append(ingest(project,still,**rights)['asset']['id'])
            recipe={'song':{'asset_id':music['asset']['id']},
                    'creative_direction':{'title':'Rounded scenes','treatment':'test fixture','route':'custom'},
                    'shots':[{'asset_id':ident,'duration_us':duration} for ident,duration in
                             zip(clips,(207_000,207_000,186_000))]}
            destination='internal-test'
            prepare(project,recipe,destination=destination)
            self.assertEqual(advance(project,destination=destination)['next'],'gate-a')
            project.approve('A','fixture reviewer')
            self.assertEqual(advance(project,destination=destination)['next'],'gate-b')
            project.approve('B','fixture reviewer')
            outcome=advance(project,destination=destination)
            self.assertEqual(outcome['next'],'gate-c')
            self.assertEqual(advance(project,destination=destination),outcome)
            receipt=read_json(project.root/'preview/music-r1.render.json')
            self.assertEqual(receipt['frames'],36)
            self.assertEqual([row['frames'] for row in receipt['inputs']['scene_sources']],[12,13,11])
            self.assertEqual(receipt['scene_cache_hits'],[False]*3)
            handoff=Path(outcome['handoff']).relative_to(project.root).as_posix()
            project.approve('C','fixture reviewer',handoff)
            ident=library.propose(project,{'topic':'qa','title':'Scene cache','observation':'Fixture decoded',
                                          'evidence':[outcome['sha256']]})
            library.promote(project,ident,'fixture reviewer')
            self.assertEqual(library.search(project,'fixture')[0]['id'],ident)
            library.rollback(project,ident,'fixture reviewer')
            self.assertFalse(library.search(project,'fixture'))
            self.assertEqual(advance(project,destination=destination)['next'],'done')
            project.revise(scene_id='shot-2',impact='storyboard')
            timeline_path=project.root/'production/timeline.json'
            from tools.common import atomic_json
            value=read_json(timeline_path)
            value['tracks'][0]['elements'][1]['params']['visual_style']='S03'
            value['tracks'][0]['elements'][1]['params']['visual_fx']=[{'type':'vignette','angle':.35}]
            atomic_json(timeline_path,value)
            self.assertEqual(advance(project,destination=destination)['next'],'gate-b')
            project.approve('B','fixture reviewer')
            self.assertEqual(advance(project,destination=destination)['next'],'gate-c')
            receipt=read_json(project.root/'preview/music-r2.render.json')
            self.assertEqual(receipt['scene_cache_hits'],[True,False,True])

    def test_ducking_keeps_voice_and_resumes_music_after_voice(self):
        import numpy as np
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as directory:
            root=Path(directory)
            project=initialize('duck-samples',base=root,duration_us=2_000_000)
            clips=[]
            for role,frequency,start,end in [('music',440,0,2_000_000),('narration',880,500_021,1_000_021)]:
                path=root/f'{role}.wav'
                media.command('ffmpeg',['-f','lavfi','-i',f'sine=frequency={frequency}:duration=2:sample_rate=48000',path])
                asset=ingest(project,path,author='fixture',license_name='test-owned',permission='test',
                             destinations=['internal-test'])['asset']
                clips.append({'asset_id':asset['id'],'role':role,'start_us':start,'end_us':end})
            out,_=mix_clips(project,clips,duration_us=2_000_000,destination='internal-test')
            pcm,rate=media.pcm(out,48000)
            self.assertEqual(len(pcm),96_000)
            def energy(freq,start):
                samples=pcm[round(start*rate):round((start+.1)*rate)]
                wave=np.exp(-2j*np.pi*freq*np.arange(len(samples))/rate)
                return abs(np.dot(samples,wave))
            self.assertGreater(energy(880,.7),10*energy(880,.2))
            self.assertLess(energy(440,.7),energy(440,.2))
            self.assertGreater(energy(440,1.7),.85*energy(440,.2))
            normalized,hit=mix_clips(project,clips,duration_us=2_000_000,destination='internal-test',target_lufs=-18)
            self.assertFalse(hit)
            self.assertNotEqual(normalized,out)
            self.assertEqual(len(media.pcm(normalized,48000)[0]),96_000)
            self.assertTrue(mix_clips(project,clips,duration_us=2_000_000,
                                      destination='internal-test',target_lufs=-18)[1])
