DOMAIN = "akureyri_sorphirda"
GROUPS = ("sorp", "endurvinnsla")
GROUP_NAMES = {"sorp": "Blandaður úrgangur og matarleifar", "endurvinnsla": "Pappír og plast"}
ZONES = {"sameiginlegt": ("Sameiginlegt dagatal", "#64748b"), "gult": ("Gult", "#e7c300"), "appelsinugult": ("Appelsínugult", "#e67e22"), "rautt": ("Rautt", "#e53935"), "ljosblatt": ("Ljósblátt", "#42b5e8"), "dokkblatt": ("Dökkblátt", "#2967b7"), "fjolublatt": ("Fjólublátt", "#803db1"), "graent": ("Grænt", "#2eaa60"), "bleikt": ("Bleikt", "#eb48a6")}
BINS = (("blandadur", "Blandaður úrgangur", "sorp", "#50565f"), ("matarleifar", "Matarleifar", "sorp", "#23834c"), ("pappir", "Pappír og pappi", "endurvinnsla", "#236eb6"), ("plast", "Plastumbúðir", "endurvinnsla", "#873cad"))
DEFAULTS = {"sorp": "gult", "endurvinnsla": "gult", "notify_service": "none", "notify_today": False, "notify_tomorrow": False, "today_time": "07:00:00", "tomorrow_time": "20:00:00"}

MUNICIPALITIES = {
    "akureyri": ("Akureyri", {}),
    "horgarsveit": ("Hörgársveit", {
        "lonsbakki": "Lónsbakki", "hagabyggd": "Hagabyggð",
        "hjalteyri": "Hjalteyri", "dreifbyli": "Dreifbýli",
    }),
    "eyjafjardarsveit": ("Eyjafjarðarsveit", {
        "hrafnagilshverfi": "Hrafnagilshverfi", "olduhverfi": "Ölduhverfi",
        "dreifbyli": "Dreifbýli",
    }),
}
