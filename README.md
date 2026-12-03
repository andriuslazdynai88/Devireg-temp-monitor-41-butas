# DEVIreg temperatūrų stebėjimas – 41 butas

Viešas tik skaitymui skirtas temperatūrų puslapis. Termostatus susiesi ir duomenis atnaujinsi per GitHub Actions – nuolat veikiančio kompiuterio nereikia.

## 1. Patikrink GitHub Secret

Atidaryk **Settings → Secrets and variables → Actions**.

Turi būti sukurtas:
- **Name:** `CONFIG_ENCRYPTION_PASSWORD`
- **Value:** unikalus slaptažodis, bent 20 simbolių. Išsisaugok jį saugiai – jo reikės ir poravimo kodui užšifruoti, ir konfigūracijai iššifruoti.

Senojo `DEVISMART_PAIRING_CODE` Secret nebereikia; jį gali ištrinti.

## 2. Susiek termostatus

1. Iš anksto atsidaryk poravimo puslapį: https://andriuslazdynai88.github.io/Devireg-temp-monitor-41-butas/pair-code.html
2. Įvesk savo `CONFIG_ENCRYPTION_PASSWORD` ir, kai būsi pasiruošęs, sugeneruok DEVI programėlėje **Settings → Share house** kodą.
3. Poravimo puslapyje įklijuok laikiną kodą ir spausk **Encrypt code**. Puslapis užšifruoja kodą tavo naršyklėje; pats kodas į GitHub nesiunčiamas.
4. Nukopijuok užšifruotą reikšmę.
5. GitHub atidaryk **Actions → Pair DEVI thermostats → Run workflow**, į lauką `encrypted_code` įklijuok reikšmę ir paleisk.
6. DEVI programėlę palik atidarytą **Share house** ekrane, kol poravimas baigsis.

GitHub viešai rodys tik užšifruotą reikšmę, ne patį laikiną kodą. Eilėje laukiantys 20 sekundžių dabar nebereikalauja papildomai keisti GitHub Secret. Vis tiek paleisk workflow iškart po užšifravimo, nes DEVI kodas galioja ribotą laiką.

## 3. Įjunk GitHub Pages

Atidaryk **Settings → Pages**:
- Source: **Deploy from a branch**
- Branch: **main**
- Folder: **/docs**
- Spausk **Save**.

Puslapis: https://andriuslazdynai88.github.io/Devireg-temp-monitor-41-butas/

## 4. Paleisk temperatūrų nuskaitymą

Atidaryk **Actions → Update DEVI temperatures → Run workflow**. Vėliau temperatūros bus atnaujinamos automatiškai maždaug kas 15 min. GitHub gali vykdymą atidėti.

## Svarbu

- Temperatūrų puslapis viešas – jį gali matyti kiekvienas.
- Puslapyje nėra termostatų valdymo funkcijų.
- `CONFIG_ENCRYPTION_PASSWORD` neprarask.
- Naudojama neoficiali DEVI Smart biblioteka; Danfoss protokolo pakeitimai gali ją sugadinti.
