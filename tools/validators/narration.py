"""Flag script/ASR differences for listening; ASR is not ground truth."""
from difflib import SequenceMatcher
import re
import unicodedata


def tokens(text):
    return re.findall(r'[^\W_]+', unicodedata.normalize('NFC',text).casefold(),re.UNICODE)


def compare(expected, observed):
    script, heard = tokens(expected), tokens(observed)
    operations=SequenceMatcher(None,script,heard,autojunk=False).get_opcodes()
    differences=[{'kind':tag,'script':' '.join(script[a:b]),'asr':' '.join(heard[c:d])}
                 for tag,a,b,c,d in operations if tag!='equal']
    matched=sum(b-a for tag,a,b,_,_ in operations if tag=='equal')
    return {'script_words':len(script),'matched_words':matched,
            'estimated_coverage':matched/len(script) if script else None,
            'differences':differences,'status':'requires-human-listening',
            'limitation':'ASR may mistranscribe, omit or hallucinate words; compare with the audio.'}
