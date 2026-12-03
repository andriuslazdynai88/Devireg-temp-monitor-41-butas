# DEVIreg temperatūrų stebėjimas – 41 butas

Viešas tik skaitymui skirtas temperatūrų puslapis. Termostatus susiesi ir duomenis atnaujinsi per GitHub Actions – Python savo kompiuteryje nereikia.

## 1. Sukurk du GitHub Secrets

Atidaryk **Settings → Secrets and variables → Actions → New repository secret**.

Sukurk šiuos du slaptus įrašus:

1. **Name:** `DEVISMART_PAIRING_CODE`
   **Value:** laikinas kodas, kurį sugeneruosi DEVI Smart programėlėje: Settings → Share house. Įvesk kodą tik į šį GitHub Secret, ne į viešą failą ar pokalbį.
2. **Name:** `CONFIG_ENCRYPTION_PASSWORD`
   **Value:** sugalvok ilgą, unikalų slaptažodį – bent 20 simbolių. Išsisaugok jį saugiai. Jis reikalingas užšifruotai termostatų konfigūracijai iššifruoti.

## 2. Susiek termostatus

1. DEVI Smart programėlėje sugeneruok laikiną Share house kodą.
2. Įrašyk jį į `DEVISMART_PAIRING_CODE` secret.
3. Atidaryk **Actions → Pair DEVI thermostats → Run workflow**.
4. Palauk, kol veiksmas baigsis sėkmingai. Jis suras termostatus ir į repozitoriją įrašys tik užšifruotą konfigūraciją.
5. Po sėkmingo susiejimo ištrink `DEVISMART_PAIRING_CODE` secret. Jo daugiau nebereikės.

**Niekada neįkelk nešifruoto devismart.json į repozitoriją.** Viešame repozitorijoje bus tik užšifruotas failas `docs/devismart.enc`.

## 3. Įjunk GitHub Pages

Atidaryk **Settings → Pages**:
- Source: **Deploy from a branch**
- Branch: **main**
- Folder: **/docs**
- Spausk **Save**.

Puslapis: https://andriuslazdynai88.github.io/Devireg-temp-monitor-41-butas/

## 4. Paleisk pirmą temperatūrų nuskaitymą

Atidaryk **Actions → Update DEVI temperatures → Run workflow**. Vėliau temperatūros bus atnaujinamos automatiškai maždaug kas 15 min. GitHub gali vykdymą atidėti.

## Svarbu

- Temperatūrų puslapis viešas – jį gali matyti kiekvienas, turintis nuorodą.
- Puslapyje nėra termostatų valdymo funkcijų.
- `CONFIG_ENCRYPTION_PASSWORD` neprarask: be jo konfigūracijos nebus galima iššifruoti.
- Naudojama neoficiali DEVI Smart biblioteka; Danfoss protokolo pakeitimai gali ją sugadinti.
