"""Turn numbers into the words a narrator would say, BEFORE they go to the TTS.
Kokoro reads "1965" as "nineteen hundred sixty five". We want "nineteen sixty five".
  1965 -> nineteen sixty five      1905 -> nineteen oh five     1900 -> nineteen hundred
  2007 -> two thousand seven       2020 -> twenty twenty        1960s -> nineteen sixties
  '60s -> sixties                  7 BC -> seven B C            Dec. 9 -> December 9 (left to Kokoro)
Usage: from spoken import say;  say("In 1965, ...")
"""
import re

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
PLURAL_TENS = {"twenty": "twenties", "thirty": "thirties", "forty": "forties", "fifty": "fifties",
               "sixty": "sixties", "seventy": "seventies", "eighty": "eighties", "ninety": "nineties"}


def two(n):
    if n < 20:
        return ONES[n]
    t, o = divmod(n, 10)
    return TENS[t] + ("" if o == 0 else " " + ONES[o])


def year(n):
    if 2000 <= n <= 2009:
        return "two thousand" + ("" if n == 2000 else " " + ONES[n - 2000])
    hi, lo = divmod(n, 100)
    if lo == 0:
        return two(hi) + " hundred"
    if lo < 10:
        return two(hi) + " oh " + ONES[lo]
    return two(hi) + " " + two(lo)


def decade(n):  # 1960 -> nineteen sixties, 1900 -> nineteen hundreds
    hi, lo = divmod(n, 100)
    if lo == 0:
        return two(hi) + " hundreds"
    w = two(lo)
    return two(hi) + " " + PLURAL_TENS.get(w, w + "s")



# names espeak gets wrong -> respellings (checked with kokoro_onnx Tokenizer, en-us)
PRON = {"Heceta": "Huh seetuh", "Baton": "Bat un", "coquina": "koh kee nuh", "Jerome": "Juh roam", "Maitha": "My tha", "Gaitha": "Guy tha", "jinn": "jin", "Cydonia": "Sigh doh nee uh", "Washoe": "Wash oh", "Tonopah": "Toe nuh pah", "Inveraray": "Inver air ee", "Gagel": "Gah gel", "Monteleone": "Monty leh oh nee", "Begere": "Beh zhair", "Kubrick": "Koo brick", "Čachtice": "Chock tee tseh", "Báthory": "Bah toree", "Visegrad": "Vishegrahd", "Hunyadi": "Hoon yodee", "Corvin": "Korvin", "Eyam": "Eem", "Okunoin": "Oh koo no een", "Koyasan": "Koh yah sahn", "Hunedoara": "Hoo neh dwah rah", "Boleyn": "Bullen", "Bodie": "Bohdee", "Sedlec": "Sedlets", "Aspairt": "Ahs-pair", "Philibert": "Fee-lee-bear", "Hallstatt": "Hall-shtat", "Evora": "Ehvora", "Evora's": "Ehvora's", "Frantisek": "Frantishek", "Schwarzenberg": "Schwarzen berg", "Glattke": "Glat-kee", "Golgotha": "Gol-guh-thuh", "911": "nine one one", "NOAA": "Noah", "NOAA's": "Noah's", "Cthulhu": "kuh Thoo loo", "Hokkaido": "Hoh kydoh", "Quesnel": "Kwuhnell", "Okiku": "Ohkeeku", "Eikichi": "Eh-kee-chee",
        "Tavernier": "Tavernyay", "Bagans": "Baygans", "Toschi": "Toskee", "Estes": "Esteez", "Ina": "Eyena", "Francisville": "Fransisville", "Villisca": "Vuh-Lisska", "Heilstatten": "Hile-shtetten", "Hoia": "Hoya", "Baciu": "Bah-choo", "Cluj": "Kloozh", "Napoca": "Nah-poka", "Laveau": "La voh", "Speidel": "Spy-dell", "Swifte": "Swift", "Honecker": "Honnecker", "Glasnevin": "Glass nevvin", "Askew": "Asskew", "Recoleta": "Reckoh letta", "Rufina": "Roo feena", "Cambaceres": "Kahm bah sair ess", "Pittee": "Pitty", "Colne": "Cohln", "Alizon": "Alison", "Chattox": "Chat ox", "Close": "Clohss", "Gibo": "Gee boh", "Aiko": "Eye koh", "Gaol": "Jail", "gaol": "jail", "Wallachia": "Wa lay kia", "Wallachian": "Wa lay kian", "Dmitry": "Dmeetree", "Glamis": "Glahms", "Lachaise": "La shez", "Père": "Pair", "Pere": "Pair", "Dalou": "Dah loo", "Epstein": "Ep stine", "Kardec": "Kar dek", "Markievicz": "Mar kyeh vitch", "Brissac": "Bree sack", "Brézé": "Bray zay", "Loire": "Lwahr", "Château": "Shah toe"}

# phoneme-level fixes (Kokoro en-us phonemes -> what bm_lewis should say); applied via speak()
PHONFIX = {"kˈɑːkspʊɹ": "kˈɒkspɜː", "ˈɑːɡdən": "ˈɒɡdən", "dˈɑːɡz": "dˈɒɡz", "ɹˈɑːʔn": "ɹˈɒtən", "hˈɑːlʌb": "hˈoʊlʌb", "bˈɑːm": "bˈɒm", "spˈɑːnsɚd": "spˈɒnsəd", "jˈɑːt": "jˈɒt", "kˈɑːŋɡɹəs": "kˈɒŋɡɹəs", "dˈɑːnəld": "dˈɒnəld", "sˈɑːdɚ": "sˈɒdə", "ˈɑːbdʒɛkt": "ˈɒbdʒɛkt", "ˈɑːfɪsɚ": "ˈɒfɪsə", "sˈɑːlvd": "sˈɒlvd", "sˈʌmbɑːdi": "sˈʌmbədi", "kˈæluːmɪt": "kˈæljʊmˌɛt", "dʒˈuːkæt": "dˈʌkət", "ɹˈɛndəlʃˌæm": "ɹˈɛndəlʃəm", "wˈɑːtʃmən": "wˈɒtʃmən", "pˈɑːɾɚz": "pˈɒtəz", "lˈɑːɾi": "lˈɒti", "ˈɑːpɚɹˌeɪɾɚz": "ˈɒpəɹˌeɪtəz", "nˌɑːɾɐv": "nˌɒtəv", "bˈɑːlə": "bˈɑlə", "maɪ θˈɑː": "mˈaɪθə", "ɡˈaɪ θˈɑː": "ɡˈaɪθə", "lˈɑːk": "lˈɒk", "lˈɑːdʒ": "lˈɒdʒ", "tˈɑːd": "tˈɒd", "ˈɑːnɪst": "ˈɒnɪst", "ˈɑːnlaɪn": "ˈɒnlaɪn", "ʌnsˈɑːlvd": "ʌnsˈɒlvd", "ɡwɑːdˈælkənəl": "ɡwˌɒdəlkənˈæl", "wˈɑːʃ ˈoʊ": "wˈɒʃoʊ", "dʒɪˈɑːlədʒˌɪst": "dʒiˈɒlədʒɪst", "kˈɑːnvɪkts": "kˈɒnvɪkts", "hˈæsɚɹˌɑːt": "hˈæsəɹˌɒt", "kəmstˈɑːk": "kˈɒmstɒk", "dˈɑːk": "dˈɒk", "hˈɪkɑːk": "hˈɪkɒk", "hˈɑːlɪdˌeɪ": "hˈɒlɪdˌeɪ", "ɑːktˈoʊbɚ": "ɒktˈoʊbə", "tˈɑːm": "tˈɒm", "kˈɑːlɪdʒ": "kˈɒlɪdʒ", "dˈɑːlɚz": "dˈɒləz", "ɡˈɑːt": "ɡˈɒt", "bˈɑːbi": "bˈɒbi", "hˈæŋkɑːk": "hˈæŋkɒk", "kˈɑːnsɚt": "kˈɒnsət", "kˈɑːntækt": "kˈɒntækt", "kˈɑːpi": "kˈɒpi", "nˈoʊbɑːdi": "nˈoʊbɒdi", "baɪˈɑːɡɹəfɚ": "baɪˈɒɡɹəfə", "klˈɑːzɪts": "klˈɒzɪts", "dɹˈɑːp": "dɹˈɒp", "bˈɑːɾəm": "bˈɒtəm", "bˈɑːks": "bˈɒks", "ɡˈɑːθɪk": "ɡˈɒθɪk", "hˈɑːstɪdʒᵻz": "hˈɒstɪdʒᵻz", "ˈɑːfɪsɚz": "ˈɒfɪsəz", "ˈeɪmɑːs": "ˈeɪməs", "dʒˈɑːnsən": "dʒˈɒnsən", "dʒˈɑːn": "dʒˈɒn", "hˈɑːspɪɾəl": "hˈɒspɪtəl", "bˈɑːni": "bˈɒni", "bˈɑːdmɪn": "bˈɒdmɪn", "tˈɑːp": "tˈɒp", "hˈɑːloʊ": "hˈɒloʊ", "mˈɑːmpɛsən": "mˈɒmpɛsən", "kˈeɪvaʊ": "kævˈoʊ", "bˈɑːkst": "bˈɒkst", "bˈɑːnɐpˌɑːɹt": "bˈoʊnəpˌɑːɹt", "kˈɑːb": "kˈɒb", "dˈɑː lˈuː": "dæ lˈuː", "kˈɑːnjæk": "kˈɒnjæk", "lˈɑːx": "lˈɒx", "lˈɑːt": "lˈɒt", "ʃˈɑːt": "ʃˈɒt", "lˈɑːkt": "lˈɒkt", "blˈɑːɡ": "blˈɒɡ", "ˈɑːmni": "ˈɒmni", "kˈɑːʔn": "kˈɒtən", "sˈɑːlətˌɛɹi": "sˈɒlɪtɹi", "ˈɑːpɚɹˌeɪɾɪŋ": "ˈɒpəɹˌeɪɾɪŋ", "mˈɑːdɚn": "mˈɒdən", "skˈɑːtlənd": "skˈɒtlənd", "kˈɑːmɛnts": "kˈɒmɛnts", "bˈɑːb": "bˈɒb", "nˈɑːt": "nˈɒt", "ˈɑːbdʒɛkts": "ˈɒbdʒɛkts", "hˈɑːliwˌʊd": "hˈɒliwˌʊd", "mɑːntɡˈɑːmɚɹi": "mɒntɡˈʌməɹi", "ɹˈɑːk": "ɹˈɒk", "bˈɑːdiz": "bˈɒdiz", "kˈɑːnstənt": "kˈɒnstənt", "dˈɑːktɚ": "dˈɒktə", "klˈɑːk": "klˈɒk", "lˈɑːbi": "lˈɒbi", "sˈɑːl ": "sˈɒl ", "ɐpˈɑːloʊ": "ɐpˈɒloʊ", "ɹˈuːdɑːlf": "ɹˈuːdɒlf", "fˈɑːloʊd": "fˈɒloʊd", "plˈɑːts": "plˈɒts", "ˌɑːkɪnˈɑːwə": "ˌoʊkɪnˈɑːwə", "ɹˈɑːbɚt": "ɹˈɒbət", "ɹˈɑːbd": "ɹˈɒbd", "skˈɑːɾɪʃ": "skˈɒtɪʃ", "blˈɑːk": "blˈɒk", "kˈɑːŋkɹiːt": "kˈɒŋkɹiːt", "kˈɑːpɚ": "kˈɒpə", "kˌɑːlɚɹˈɑːdoʊ": "kˌɒləɹˈɑːdoʊ", "kˈɑːmɛnt": "kˈɒmɛnt", "smˈɔːlpɑːks": "smˈɔːlpɒks", "əkɹˈɑːs": "əkɹˈɒs", "hˈɑːt": "hˈɒt", "spˈɑːt": "spˈɒt", "stˈɑːpt": "stˈɒpt", "bˈɑːdi": "bˈɒdi", "bɹˈɑːnz": "bɹˈɒnz", "ɪmpˈɑːsᵻbəl": "ɪmpˈɒsᵻbəl", "pˈædlɑːk": "pˈædlɒk", "sɑːɹkˈɑːfəɡəs": "sɑːɹkˈɒfəɡəs", "spˈɑːɾᵻd": "spˈɒtᵻd", "dˈɑːl": "dˈɒl", "hˈɑːlzɚ": "hˈoʊltsɚ", "mˈɑːnɪtˌɛɹi": "mˈɒnɪtəɹi", "ˈɑːɾoʊ": "ˈɒtoʊ", "hˈɑːbi": "hˈɒbi", "hˌɑːspɪtˈælᵻɾi": "hˌɒspɪtˈælᵻti", "pˈɑːd": "pˈɒd", "mˈɑːnjuːmənts": "mˈɒnjuːmənts", "wɪskˈɑːnsɪn": "wɪskˈɒnsɪn", "wˈɑːʃɪŋtən": "wˈɒʃɪŋtən", "bˌɑːneɪvˈɛntʃɚ": "bˌɒnəvˈɛntʃə", "nˈɑːks": "nˈɒks", "nˌɑːt": "nˌɒt", "skwˈɑːl": "skwˈɔːl", "vɑːlkˈænɪk": "vɒlkˈænɪk", "vˌɑːləntˈɪɹ": "vˌɒləntˈɪə", "wˈɑːts": "wˈɒts", "wˈɑːtʃ": "wˈɒtʃ", "ɡɑːt": "ɡɒt", "ʃˈɑːp": "ʃˈɒp", "dɪvˈɜːɹuː": "dˈɛvəɹoʊ"}  # Bobby: en-us /ɑː/ sounds like "Barbie" in bm_lewis (Dec 3 whisper check)


PRON.update({"Pinchot": "Pin show", "CeSar": "Seezar", "Monte": "Monty"})  # Dec 20
PHONFIX.update({"hˈɑːfmən": "hˈɒfmən", "dˈɑːni": "dˈɒni"})  # Hoffman, Donnie (Dec 29 PM)
PHONFIX.update({"nˈɑːk": "nˈɒk", "dˈɑːn ": "dˈɒn "})  # knock (Dec 20)
PHONFIX.update({"æʃtˈæbjʊlə": "ˌæʃtəbjˈuːlə", "fiˈɑːnsˈeɪ": "fiˈɒnseɪ", "fɚɡˈɑːʔn": "fəɡˈɒtən", "mˈɑːnjuːmənt": "mˈɒnjuːmənt", "pɹˈɑːbəbli": "pɹˈɒbəbli", "θɹˈɑːɾəl": "θɹˈɒtəl"})  # Dec 21 (Ashtabula = ash tuh BYOO luh)
def speak(k, text, **kw):
    """Kokoro create() with say() + PHONFIX. Use instead of k.create(say(text), ...)."""
    t = say(text)
    ph = k.tokenizer.phonemize(t, kw.get("lang", "en-us"))
    if any(a in ph for a in PHONFIX):
        for a, b in PHONFIX.items():
            ph = ph.replace(a, b)
        return k.create(ph, is_phonemes=True, **kw)
    return k.create(t, **kw)


def say(text):
    for k, v in PRON.items():
        text = re.sub(r"\b%s\b" % k, v, text)
    text = re.sub(r"\b(1[0-9]{2}|20[0-9])0s\b", lambda m: decade(int(m.group(1) + "0")), text)
    text = re.sub(r"\b(1[0-9]{3}|20[0-9]{2})(?!\d)", lambda m: year(int(m.group(1))), text)
    text = re.sub(r"[‘']([2-9])0s\b", lambda m: PLURAL_TENS[TENS[int(m.group(1))]], text)
    text = re.sub(r"\b(\d{1,3})\s?(BC|AD|BCE|CE)\b", lambda m: two(int(m.group(1))) + " " + " ".join(m.group(2)) if int(m.group(1)) < 100 else m.group(0), text)
    return text


if __name__ == "__main__":
    for s in ["1965", "In the late 1960s, a killer", "1905", "1900s", "2007", "2020", "1817.", "1735,", "the '60s", "7 BC", "1200 feet"]:
        print(s, "->", say(s))
PHONFIX.update({"ɹˈɑːnəld": "ɹˈɒnəld", "hˈɑːmɪsˌaɪd": "hˈɒmɪsˌaɪd"})  # Dec 22 PM
PRON.update({"Euterpe": "You turpee"})  # Dec 22 PM (Star of India's first name)
PHONFIX.update({"ˈɔːtɑːpsi": "ˈɔːtɒpsi", "fˈɑːloʊ": "fˈɒloʊ", "ɹˈɑːt": "ɹˈɒt"})  # Dec 24 PM (autopsy, follow, rot)
PHONFIX.update({"dʒˈɑːb": "dʒˈɒb"})  # Dec 25 PM (job)

PRON.update({"Schons": "Shones"})  # Dec 28 (Yuba County Five)
PRON.update({"Fugate": "Few gate", "Chiricahua": "Cheery kah wah", "Ruess": "Roo ess", "Escalante": "Eskalantee", "Dody": "Doe dee", "Kolb": "Kohlb"})  # Dec 28 (3 park disappearances)
PRON.update({"Buchert": "Buck ert", "Mantua": "Man a way", "Huston": "Hew ston", "Panzanella": "Pan za nella"})  # Dec 29 (Portage County UFO; Mantua, Ohio is said "MAN-a-way")
PHONFIX.update({"kˈɑːnweɪ": "kˈɒnweɪ", "pɹˈɑːdʒɛkt": "pɹˈɒdʒɛkt", "sˈɑːlɑːn": "sˈoʊlən", "ɐstɹˈɑːnəmɚ": "ɐstɹˈɒnəmə", "ˈɑːfɪs": "ˈɒfɪs", "ʃˈɑːk": "ʃˈɒk", "skwˈɑːdɹən": "skwˈɒdɹən"})
PRON.update({"Archtor": "Arktor"})  # Dec 31 (Flannan Isles)
PHONFIX.update({"ɡˈɑːd": "ɡˈɒd", "ɹˈɑːdɹɪk": "ɹˈɒdɹɪk", "ˈɑːntʊ": "ˈɒntʊ", "pˈɑːts": "pˈɒts", "pˈɑːpjʊlɚ": "pˈɒpjʊlə", "pɹˈɑːbləm": "pɹˈɒbləm", "swˈɑːp": "swˈɒp", "wˈɑːʃt": "wˈɒʃt", "kˈɑːpɪd": "kˈɒpɪd", "kˈɑːpɪɪŋ": "kˈɒpɪɪŋ", "mˈɛləŋkˌɑːli": "mˈɛlənkəli"})  # Dec 31
PHONFIX.update({"mˈɑːsbi": "mˈɒzbi"})  # Jan 8 Short (Mosby)
PHONFIX.update({"sˈɑːkɚɹˌoʊ": "səkˈɔːɹoʊ", "zˈæmɔːɹə": "zəmˈɔːɹə", "tʃˈɑːvɛz": "tʃˈɑvɛz", "bˈaɪənz": "bˈɜːnz", "lˈɪnəs": "lˈaɪnəs", "lˈɑːni": "lˈɒni", "ˈɛnɪbˌɑːdi": "ˈɛnɪbˌɒdi", "nˈoʊbɑːdi": "nˈoʊbədi", "sˈʌmbɑːdi": "sˈʌmbədi", "bˈɑːɾəm": "bˈɒtəm", "kænˈɑːt": "kˈænɒt", "kˈɑːlɪdʒ": "kˈɒlɪdʒ", "kˈɑːmɛnts": "kˈɒmɛnts", "kˈɑːpi": "kˈɒpi", "dˈɑːkjuːməntᵻd": "dˈɒkjuːmɛntɪd", "dˈɑːts": "dˈɒts", "dɹˈɑːpt": "dɹˈɒpt", "hˈɛlɪkˌɑːptɚ": "hˈɛlɪkˌɒptə", "ˈɑːnɪst": "ˈɒnɪst", "hˈɑːt": "hˈɒt", "nˈɑːt": "nˈɒt", "əklˈɑːk": "əklˈɒk", "pˈɑːsᵻbəl": "pˈɒsɪbəl", "pˈɑːsᵻbli": "pˈɒsɪbli", "ɹˈɑːkɪt": "ɹˈɒkɪt", "spˈɑːt": "spˈɒt", "stˈɑːp": "stˈɒp", "tˈɑːp": "tˈɒp", "ɡˈɑːt": "ɡˈɒt"})  # Jan 1 2027 (Socorro UFO)
PHONFIX.update({"kwˌɪntɐnˈɪlə": "kˌiːntənˈiːjə"})  # Jan 1 2027: Quintanilla = keen tuh NEE yuh (replaces the PRON respelling, whisper heard "Tarni Yar")
PHONFIX.update({"dʒˈækɑːbsən": "dʒˈeɪkəbsən", "kˈɑːm": "kˈɑm", "bˈɑːɾəl": "bˈɒtəl", "swˈɑːmps": "swˈɒmps", "kˌɑːnfɪdˈɛnʃəl": "kˌɒnfɪdˈɛnʃəl", "kˈɑːmən": "kˈɒmən", "ˈɑːpəzˌɪt": "ˈɒpəzɪt", "ˈɛvɹɪbˌɑːdi": "ˈɛvɹɪbˌɒdi", "ˈɑːkɹɐkˌoʊk": "ˈoʊkɹəkˌoʊk"})  # Jan 2 2027 (Carroll A. Deering)
PHONFIX.update({"pˈiːɾɚ": "pˈiːtə"})  # Jan 2 2027 (Peter)
