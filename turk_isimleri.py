"""Türkçe isim tespiti: yaygın kadın isimleri listesi + Türkçe'ye özgü harfler."""

ISIMLER = set("""
ada adile afet ahsen ahu akasya aleyna alara alev aliye almila alya ameda arzu asena asiye aslı aslıhan asya
ayben aybüke ayça aydan ayfer aygül aylin ayla aynur aysel aysu ayşe ayşegül aytaç azra bahar banu basak başak
begüm belgin belinay belis benan berfin bengisu bengü beren berfu berna berrak beste betül beyza bilge bilgen
burcu buse büşra cansu canan cemile ceren ceyda ceylan cemre cennet damla defne demet deniz derin derya dicle
didem dilan dilara dilay dilek dilruba dilşad döne duru duygu dünya ebru ece eda ela elçin elif elifnur elvan
emel emine emine esin esma esra eylül ezgi feride fadime fatma fatoş feyza figen filiz funda füsun gamze gaye
gizem gonca gökçe gökçen gözde gül gülay gülbahar gülben gülcan gülden güler gülizar gülsen gülşen gülten
gülsüm güneş günay güzin hacer hale halime hande hanife hatice havva hayal hazal hilal hülya ilayda ilkay ilknur
inci ipek irem işıl kader kardelen kevser kezban kıymet kübra lale leman leyla mehtap melek melike melis melisa
meltem meral merve meryem mine miray müge mukaddes münevver nagehan naz nazlı nazife necla nehir nergis neslihan
nesrin neşe nevin nihan nil nilay nilgün nilüfer nisa nur nuran nurcan nurgül nurhan nursel nurşen öykü özge
özlem öznur pelin pembe petek pınar rabia reyhan rukiye rümeysa sabiha saadet sacide safiye sanem sedef seda
sedanur sema semra serap seray serpil sevda sevgi sevil sevim sevinç seyma sibel simge sinem songül su sudenaz
sude sultan sümeyye şebnem şeyma şenay şerife şule şükran tuba tuğba tuğçe tülay tülin türkan ülkü ümran ümmühan
yağmur yaprak yasemin yeliz yeşim yıldız yonca zehra zerrin zeynep zübeyde zuhal zümra
""".split())

TURKCE_HARFLER = set("çğışöü")


def turkce_isim(isim):
    """İlk kelime listede varsa ya da Türkçe harf içeriyorsa True. İsim küçük harfle gelmeli."""
    kelime = isim.split()[0] if isim.split() else ""
    return kelime in ISIMLER or any(h in TURKCE_HARFLER for h in kelime)
