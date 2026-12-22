"""pip install -e ".[en-core]" pytest && python -m pytest tests"""
import subprocess
import sys

import pytest

from misaki import en, espeak

TEXT = "Dr. Smith paid $12.50 for 3 zorbleflaxes in 1999."
PHONEMES = {False: "dˈɑktəɹ smˈɪθ pˈAd twˈɛlv dˈɑləɹz ænd fˈɪfti sˈɛnts fɔɹ θɹˈi zˈɔɹbᵊlflˌæksᵻz ɪn nˌIntˈin nˈIndi nˈIn.", True: "dˈɒktə smˈɪθ pˈAd twˈɛlv dˈɒləz and fˈɪfti sˈɛnts fɔː θɹˈiː zˈɔːbᵊlflˌaksɪz ɪn nˌIntˈiːn nˈInti nˈIn."}


@pytest.fixture(params=[False, True], ids=["us", "gb"])
def british(request):
    return request.param


def test_the_phonemes_are_those_of_misaki_0_9_4(british):
    phonemes, _ = en.G2P(british=british, fallback=espeak.EspeakFallback(british=british))(TEXT)
    assert phonemes == PHONEMES[british]


def test_a_given_nlp_is_the_one_used_and_no_model_is_loaded(british, monkeypatch):
    nlp, asked = en.G2P.load_nlp(), []
    monkeypatch.setattr(en.spacy, "load", lambda *a, **k: pytest.fail("a model was loaded"))
    g2p = en.G2P(british=british, fallback=espeak.EspeakFallback(british=british),
                 nlp=lambda text: asked.append(text) or nlp(text))
    assert g2p(TEXT)[0] == PHONEMES[british] and asked == [TEXT]


def test_english_with_espeak_needs_no_pytorch():
    code = ("import sys; sys.modules['torch'] = sys.modules['transformers'] = None\n"
            "from misaki import en, espeak\n"
            "print(en.G2P(fallback=espeak.EspeakFallback(british=False))('Hello.')[0])")
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip()
