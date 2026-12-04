# Akureyri Sorphirða fyrir Home Assistant

Fáðu næstu sorphirðu fyrir þitt hverfi í dagatali og skynjurum Home Assistant. Þú getur líka fengið áminningu daginn áður eða þegar tæmingartímabil hefst.

**Tengt verkefni:** [Akureyri Sorphirða Card](https://github.com/Klaufi/akureyri-sorphirda-card) sýnir sorphirðuna á mælaborðinu.

## Settu samþættinguna upp með HACS

1. Opnaðu **HACS → ⋮ → Custom repositories**.
2. Límdu inn `https://github.com/Klaufi/akureyri-sorphirda-integration`, veldu **Integration** og smelltu á **Add**.
3. Finndu **Akureyri Sorphirða** í HACS, veldu **Download** og endurræstu Home Assistant.
4. Farðu í **Settings → Devices & services → Add integration** og veldu **Akureyri Sorphirða**.
5. Veldu sveitarfélag og síðan hverfi eða svæði fyrir heimilið. Á Akureyri velurðu bæði litasvæðin. Liturinn getur verið ólíkur fyrir sorp og matarleifar annars vegar og pappír og plast hins vegar.

## Dagatal, tilkynningar og mælaborð

- **Dagatal.** Opnaðu **Calendar** í Home Assistant til að sjá tæmingar fyrir blandaðan úrgang, matarleifar, pappír og plast.
- **Tilkynningar.** Þær eru óvirkar sjálfgefið. Opnaðu **Settings → Devices & services → Akureyri Sorphirða → Configure** til að velja tilkynningu í Home Assistant eða síma með Companion App. Þar velurðu líka hvort og hvenær á að minna á tæmingu daginn áður eða á upphafsdegi. Tímarnir fylgja tímabelti Home Assistant.
- **Sjálfvirknireglur.** Undir **Entities** finnurðu næstu tæmingu, daga til tæmingar og skynjara sem segja hvort tímabil er í gangi, hefst í dag eða hefst á morgun. [Dæmi um sjálfvirknireglu](examples/automation.yaml)
- **Mælaborð.** Þú getur notað innbyggt dagatalskort Home Assistant eða sett upp sérstakt sorphirðukort. Veldu **Nota integration** í því korti til að nota svæðin sem þú stilltir hér.

Dagatal Akureyrar gildir til **31. desember 2026**. Tímabil fyrir pappír og plast eru áætluð. Áminningar miðast við upphaf tímabils og falla niður þegar dagatalið rennur út. [Sorphirðudagatöl Terra](https://www.terra.is/um-terra/mottokustodvar/akureyri)
