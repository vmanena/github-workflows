# github-workflows

Sdílené postupy pro GitHub Actions, které používám při údržbě svých webů. Společnou logiku upravuji na jednom místě. V každém projektu si vybírám, kterou verzi použiju a kdy se má spouštět.

## Přehled webů

[Historie aktualizací](LOG.md) · [Spustit nebo zkontrolovat sběr dat](https://github.com/vmanena/github-workflows/actions/workflows/astro-report.yml)

<!-- sites -->
| Projekt | Astro v main | Poslední běh | Stav |
|---|---|---|---|
| Hesla | 7.5.3 | [01. 01. 2027 15:52](https://github.com/vmanena/hesla/actions/runs/53154616399) | 🟢 Kontrola proběhla |
| Platby | 7.5.4 | [01. 01. 2027 16:09](https://github.com/vmanena/platby/actions/runs/53156597401) | 🟢 Kontrola proběhla |
| Blog Živé tabule | 7.5.3 | [01. 01. 2027 16:13](https://github.com/vmanena/zivatabule-blog/actions/runs/53157018890) | 🟢 Kontrola proběhla |
| Tipy Živé tabule | 7.5.3 | [01. 01. 2027 16:18](https://github.com/vmanena/zivatabule-tipy/actions/runs/53157611324) | 🟢 Kontrola proběhla |
| První mobil | 7.5.3 | 01. 01. 2027 16:24 | 🟢 Kontrola proběhla |
<!-- endsites -->

Přehled se obnovuje denně v 08:15 UTC. Časy v tabulce odpovídají Praze. Verze pochází z package-lock.json, případně z package.json. Stav ukazuje poslední dokončenou kontrolu nebo otevřený návrh. U soukromého projektu se nezveřejňují interní odkazy ani výpisy chyb.

Pro První mobil používá sběr tajný údaj `PRVNIMOBIL_READ_TOKEN` v tomto repozitáři. Stačí fine-grained token omezený na jediný projekt s oprávněním číst Actions, Contents a Pull requests.

## Automatické aktualizace Astra

[Astro patch](.github/workflows/astro-shared.yml) kontroluje návrhy aktualizací od Dependabotu. Automaticky může sloučit jen opravu v rámci stejné vedlejší verze, například přechod z 7.5.3 na 7.5.4. Přechod na 7.6.0 nebo 8.0.0 nechávám na ruční kontrolu.

1. Dependabot každý týden vyhledá aktualizace. Jednotlivé weby denně kontrolují otevřené pull requesty.
2. Workflow vybere návrh aktualizace Astra od Dependabotu. Změny se musí omezit na `package.json` a případně `package-lock.json`. Pokud větev zaostává za `main`, workflow ji před testy aktualizuje a ověří oba rodiče nového commitu. Při konfliktu se zastaví. Ve zkušebním režimu spojí změny pouze v dočasné pracovní kopii.
3. V prostředí s oprávněním pouze ke čtení nainstaluje závislosti, sestaví web a v Chromu ověří titulek a hlavní nadpis úvodní stránky.
4. Od vydání opravy musí uplynout alespoň 48 hodin. Před sloučením workflow znovu ověří stav návrhu, výsledky kontrol a to, že se testovaný kód nezměnil.
5. U čtyř webů napojených na Git čeká workflow až deset minut na úspěšnou kontrolu Cloudflare Pages pro přesný commit návrhu. V Cloudflare Pages musí být povolené náhledy větví Dependabotu. Chybějící, přeskočená nebo neúspěšná kontrola automatické sloučení zastaví. První mobil sestavuje GitHub a publikuje přes Wrangler.
6. Po sloučení workflow porovná obsah souboru `/build-id.txt` s otiskem SHA-256 identifikátoru sloučeného commitu a zkontroluje hlavní nadpis úvodní stránky. Pokud se nasazení nepotvrdí, běh skončí chybou. Ke zpětnému vrácení změn nedojde automaticky.

## Kde workflow používám

- [Hesla](https://hesla.manena.info/)
- [Platby](https://platby.manena.info/)
- [Blog Živé tabule](https://blog.zivatabule.cz/)
- [Tipy Živé tabule](https://tipy.zivatabule.cz/)
- [První mobil](https://prvnimobil.info/) při sestavení vytváří také PDF. Po sloučení spouští vlastní workflow **Web a PDF** podle výstupu `merged`. Přístupové údaje ke Cloudflare zůstávají v projektu.

## Nastavení a údržba

Každý projekt má v souboru `.github/workflows/astro-updates.yml` vlastní rozvrh, adresu webu (`url`) a volbu automatického sloučení (`publish`). [Příklad nastavení pro Hesla](https://github.com/vmanena/hesla/blob/main/.github/workflows/astro-updates.yml).

Pro kontrolu bez sloučení nastavte `publish: false`. Při ručním spuštění přes **Actions → Astro updates → Run workflow** se uplatní nastavení projektu, takže může dojít i ke sloučení.

Odkaz v `uses` obsahuje úplné SHA commitu. Novou verzi sdíleného workflow zavedete změnou SHA v jednotlivých projektech. Výsledky běhů najdete v záložce **Actions** příslušného webu.
