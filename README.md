# Akureyri Sorphirða – Home Assistant integration

**v2.0.0 · Fyrsta integration-útgáfa** · Óopinbert samfélagsverkefni, ótengt Terra og Akureyrarbæ.

Local integration fyrir sorphirðu í Akureyrarbæ. Öll 14 litasvæðadagatölin frá 2026 (6 fyrir blandaðan úrgang og matarleifar, 8 fyrir pappír og plast). Engin skráning, API-lykill eða nettenging nauðsynleg. 2027 gögn vantar; viðbótin býr ekki til áætlaðar 2027 dagsetningar.

## Uppsetning

1. Birtu innihald þessa pakka í rót nýs GitHub repository, t.d. `akureyri-sorphirda-integration`. Ekki yfirskrifa repository dashboard-kortsins.
2. Bættu því við í HACS → Custom repositories → **Integration** og halaðu niður. Ef HACS er ekki tiltækt má afrita `custom_components/akureyri_sorphirda` í HA `/config/custom_components/`.
3. Endurræstu Home Assistant.
4. Settings → Devices & services → Add integration → **Akureyri Sorphirða**. Veldu bæði litasvæði eftir hverfaheitum. Hverfin geta verið á mismunandi litum í tveimur dagatölum. Ein heimilisuppsetning í hverju HA-kerfi.
5. Tilkynningar eru óvirkar sjálfgefið. Veldu skráða `notify.mobile_app_*` aðgerð eða innri Home Assistant tilkynningu; virkjaðu upphafsdag og/eða daginn áður. Breyttu tímanum (07:00 og 20:00 sjálfgefið). Ef síminn birtist ekki skaltu fyrst setja upp Companion App og prófa notify aðgerðina. `notify.send_message` entities og önnur sérsniðin tæki má nota með automation.
6. Breyttu stillingum síðar undir Configure á integration-inu. Tímar miðast við stillt tímabelti HA (veldu Atlantic/Reykjavik).

### Fyrir GitHub eiganda

`manifest.json` er inni í `custom_components/akureyri_sorphirda/`. Settu `documentation` og valfrjálst `issue_tracker` á raunverulega GitHub-slóð og `codeowners` á þitt @notandanafn ef þú vilt. Gefðu út release `v2.0.0`. Lágmarks HA 2025.6 er valið sem markmið, ekki staðfest samhæfisprófun; nýrri HA útgáfur styðja einnig liti dagatalsins.

## Entities

- Fjórir read-only calendar entities: Blandaður úrgangur (grár), Matarleifar (grænn), Pappír og pappi (blár), Plastumbúðir (fjólublár).
- Fyrir báða hópa: næsta tæming (date sensor), dagar í tæmingu (0 á meðan tímabil stendur), og þrír binary sensors (tímabil í dag, tímabil hefst í dag, tímabil hefst á morgun).
- Dagatalsgögn: sensor með merkta `akureyri_sorphirda_data` eigind, svæðastillingum og öllum ársgögnum. Staða `expired` þegar árinu lýkur. Stórar gagnalistaeigindir eru undanskildar Recorder.

Nákvæm entity ID ráðast af entity registry og tungumáli HA. Finndu þau í Settings → Devices & services → Akureyri Sorphirða → Entities. Notaðu viðeigandi ID í YAML-dæmum.

## Dagatal og kort

Í HA Calendar panel má velja dagatölin fjögur og liti þeirra. Einnig er hægt að bæta venjulegu Calendar card á dashboard og velja Month og fjögur dagatöl. Sjá `examples/dashboard.yaml` (skiptu út entity ID).

Sækja má sérstakt HACS Dashboard repository `akureyri-sorphirda-card` v2.0.0. Það heldur Classic, Bubble og Visual Editor og bætir við mánaðarsýn. Veldu Nota integration til að nota svæði og gögn beint úr þessari viðbót; valkostir: heimili eða öll litasvæði, litir úrgangsflokka eða litasvæðis. Engin myndaskrá nauðsynleg. Dashboard-kortið getur líka keyrt sjálfstætt með innbyggðu 2026 dagatali.

## Automations

Þú þarft ekki blueprint: veldu binary sensor `tæming hefst í dag` sem state trigger (on) eða time trigger kl. 07:00 + condition að sensor sé on, og bættu við ljós, tilkynningu eða aðgerð. Fyrir daginn áður velurðu `tæming hefst á morgun`. Tímatrigger með condition forðast að ljós kvikni við miðnætti. Calendar trigger er líka mögulegur en veldu aðeins eitt dagatal úr hverjum flokkapari til að forðast tvítekningu.

Valfrjálst Blueprint: afritaðu `blueprints/automation/akureyri_sorphirda/sorphirda.yaml` í `/config/blueprints/automation/akureyri_sorphirda/` eða importaðu raw GitHub slóðina eftir birtingu. HACS integration uppsetning afritar ekki Blueprint sjálfkrafa. Veldu skynjara, klukku og aðgerðir í HA UI. Dæmi: láta eldhúsljós verða græn, senda push, lesa skilaboð í hátalara. Engin ljós eða önnur tæki eru virkjuð án þess að notandi stofni automation.

## Mikilvægt um dagsetningar

Pappír og plast hafa áætluð tímabil, oft nokkra virka daga; nákvæmur dagur er óþekktur. Mánuðarkort og native calendar merkja aðeins lituðu virku dagana (ekki helgina á milli). Innbyggðar tilkynningar eru sendar aðeins á fyrsta degi tímabils og/eða deginum áður; ekki á hverjum virkum degi. Calendar triggers geta hins vegar virkjast aftur þegar tímabil heldur áfram eftir helgi. Viðbótin treystir á að HA sé í gangi á stilltum tíma og sendir ekki afturvirkar tilkynningar ef HA var slökkt. Ef dagatalið er útrunnið verða engar nýjar tilkynningar sendar og næstu dagsetningar eru óþekktar.

Heimild: [Terra – Akureyri](https://www.terra.is/um-terra/mottokustodvar/akureyri). [Sorp og matarleifar PDF](https://de.cdn-website.com/1e14b49574534d66bc529781acf4e896/files/uploaded/akureyri-blandadur-og-matarleifar-6-.pdf) · [Pappír og plast PDF](https://de.cdn-website.com/1e14b49574534d66bc529781acf4e896/files/uploaded/akureyri-pappir-og-plast-2-.pdf). Dagatöl geta breyst vegna veðurs og færðar. Engin sjálfvirk niðurhöl á PDF; viðhaldsaðili uppfærir `schedule.json` með nýjum staðfestum gögnum og gefur út release. Uppfæra þarf innbyggðu fallback gögnin í dashboard-kortinu sérstaklega ef sjálfstæð notkun er studd.

## Prófanir

`python -m unittest discover -s tests -v` · Python compile check. Prófar dagsetningalíkan, helgarbil, endurvinnslutímabil, ársenda, tilkynningadaga og öll svæði. Ekki prófað í raunverulegu Home Assistant; config flow, calendar entities, tilkynningar og HACS uppsetning þarfnast samþættingarprófs áður en útgáfa er kölluð stöðug.
