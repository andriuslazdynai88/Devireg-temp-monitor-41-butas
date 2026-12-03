# DEVIreg temperatūrų stebėjimas – 41 butas

Viešas, tik skaitymui skirtas DEVIreg Smart termostatų temperatūrų puslapis. Duomenis kas 15 min. bando atnaujinti GitHub Actions; GitHub gali vykdymą atidėti.

## 1. Vieną kartą susiek termostatus

Kompiuteryje, kuriame įdiegtas Python 3.12 arba naujesnis:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python pair_devismart.py
```

Kai programa paprašys kodo, DEVI Smart programėlėje atidaryk **Settings → Share house**, sugeneruok laikiną kodą ir įvesk jį terminale. Sukuriamas `devismart.json` failas su privačiu raktu ir termostatų ID.

**Svarbu:** `devismart.json` yra slaptas prisijungimo raktas. Nesiųsk jo el. paštu, nekelk į GitHub ir nesiųsk į pokalbį.

## 2. Įrašyk konfigūraciją į GitHub Secrets

1. Repozitorijoje atidaryk **Settings → Secrets and variables → Actions**.
2. Spausk **New repository secret**.
3. Name: `DEVISMART_CONFIG`.
4. Value: atidaryk `devismart.json`, nukopijuok visą turinį ir įklijuok į Value. Išsaugok.
5. Savo kompiuteryje ištrink `devismart.json` ir, jei reikia, išvalyk šiukšlinę.

## 3. Įjunk GitHub Pages

1. Repozitorijoje atidaryk **Settings → Pages**.
2. **Build and deployment → Deploy from a branch**.
3. Branch: `main`; Folder: `/docs`; spausk **Save**.

Puslapio adresas:
`https://andriuslazdynai88.github.io/Devireg-temp-monitor-41-butas/`

## 4. Paleisk pirmą atnaujinimą

Atidaryk **Actions → Update DEVI temperatures → Run workflow**. Kai veiksmas baigsis sėkmingai, atidaryk **Settings → Pages** ir puslapio nuorodą.

## Privatumas ir apribojimai

- Puslapis viešas: jį galės peržiūrėti bet kas, kas ras adresą. `noindex` tik prašo paieškos sistemų jo neindeksuoti; tai nėra apsauga.
- Slaptas DEVIreg raktas laikomas GitHub Actions Secret, o ne viešame faile.
- Puslapyje nėra termostatų valdymo funkcijų.
- Atnaujinimas vykdomas apytiksliai kas 15 min., bet GitHub Actions tvarkaraštis negarantuoja tikslaus laiko.
- Naudojama neoficiali `pydevismart` biblioteka; Danfoss protokolo pakeitimai gali ją sugadinti.
