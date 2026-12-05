# HelsWalks uudelleen

Kokeilukiihdyttämön vuoden 2021 kokeilun "Tekoälyavusteinen kävelykierrosopas
(HelsWalks)" https://kokeilukiihdyttamo.hel.fi/results/25 uusi versio mobiiliverkkosovelluksena.

* `index.html` – sovellus (aikabudjetti, teemat, kohteiden valinta ja reitin järjestys). Nosta `APP_VERSION` jokaisen muutoksen yhteydessä, jotta käyttäjät saavat päivitysilmoituksen.
* `data/kohteet.json` – kohteet avoimista rajapinnoista, lähteineen
* `tools/build_data.py` – skripti, joka hakee datan koko Helsingistä (`python3 tools/build_data.py`, pienempi alue: `--area kaivopuisto-kruununhaka`)
* `.github/workflows/paivita-data.yml` – sama GitHubissa: Actions → "Päivitä kohdedata" → Run workflow
* `tools/link_wikidata.py` ja `.github/workflows/linkita-wikidata.yml` – yhdistää kohteet Wikidataan (kohteen oma kuva ja Commons-kansio) ja näyttää kattavuustaulukon: Actions → "Yhdistä kohteet Wikidataan" → Run workflow
* `finna-testi.html` – kuvalähteiden testisivu (Finna ja Wikimedia Commons selaimesta)
* `docs/opastekstit.md` – suunnitelma Clauden kirjoittamille opasteksteille
* `docs/ideat.md` – idealista uusista ominaisuuksista (keskusteluista ja käyttäjäpalautteesta)
* `vendor/leaflet` – karttakirjasto Leaflet 1.9.4 (BSD-2-lisenssi)

## Lähteet

| Aineisto | Rajapinta | Lisenssi |
|---|---|---|
| Julkiset taideteokset (HAM), museot, kirkot | Palvelukartta `api.hel.fi/servicemap/v2` (palvelut 767, 961, 314) | CC BY 4.0 |
| Asemakaavoissa suojellut rakennukset (oletuksena vain ennen vuotta 1900 valmistuneet, ks. `--buildings-before`) | `kartta.hel.fi` WFS `avoindata:Asemakaavoissa_suojellut_rakennukset_alue` | CC BY 4.0 |
| Rakennusten valmistumisvuosi, kerrosluku | `kartta.hel.fi` WFS `avoindata:Rakennukset_piste_rekisteritiedot` | CC BY 4.0 |
| Historialliset valokuvat | Finna `api.finna.fi/v1/search`: koordinaattihaku (50 m) ja nimi-/osoitehaku (kuvan otsikossa oltava kohteen nimi tai osoite). Vain PDM, CC0, CC BY ja CC BY-SA. Finna estää palvelinhaut, joten sovellus hakee kuvat selaimessa reitin kohteille. | kuvakohtainen |
| Taideteosten kuvat | Palvelukartta (HAM), `picture_url` ja `picture_caption`. [Käyttöehtojen](https://www.hel.fi/palvelukarttaws/restpages/) mukaan vain ei-kaupalliseen käyttöön, merkitty datassa `nonCommercial: true`. | ei-kaupallinen |
| Kohteen omat kuvat | Wikidata (`query.wikidata.org`, yhdistetty kerran nimen/osoitteen ja sijainnin perusteella) → Commons: pääkuva (P18), kuvat joihin merkitty "kuvassa on" (P180), kohteen Commons-kansio (P373). Samat lisenssiehdot. | kuvakohtainen |
| Nykykuvat | Wikimedia Commons `commons.wikimedia.org/w/api.php` (geosearch 50 m). Vain CC0, public domain, CC BY ja CC BY-SA. | kuvakohtainen |
| Kohteiden omat kuvat | Palvelukartta, `extra.kaupunkialusta.photoUrl/photoPermission/photoSource`. Vain avoimet lisenssit (CC0, CC BY, CC BY-SA); esim. "Location only" ja HAMin taideteoskuvat (ei käyttöoikeustietoa) jätetään pois, niihin linkki palvelukartassa. | kuvakohtainen |
| Osoitehaku (sovelluksessa) | Palvelukartan haku `api.hel.fi/servicemap/v2/search` | CC BY 4.0 |
| Taustakartta | OpenStreetMap | ODbL |
| Kävelyreititys (sovelluksessa) | FOSSGIS OSRM `routing.openstreetmap.de/routed-foot` (trip). Selaimesta tulevat haut rajoitettu n. yhteen 10 sekunnissa. Vaihdettavissa `ROUTER`-oliossa (`index.html`). | ODbL (OSM) |

## Alkuperä

Sovellus on uusi toteutus Helsingin Kokeilukiihdyttämön vuoden 2021 kokeilusta "Tekoälyavusteinen kävelykierrosopas (HelsWalks)" ([kokeilun tulokset](https://kokeilukiihdyttamo.hel.fi/results/25)). Alkuperäisen idean keksijä on **Saska Lohi**. Kokeilukiihdyttämön periaatteen mukaan kokeilujen tuotokset ovat kaupungin ja muiden vapaasti hyödynnettävissä. Tämä toteutus on kirjoitettu alusta uudelleen, ja alkuperäisen demon logiikka ja ilme toimivat sen pohjana.

## Lisenssit

**Koodi** (sovellus, työkalut ja GitHub-toiminnot) on avointa lähdekoodia [MIT-lisenssillä](LICENSE), © 2026 Ville Meloni. Sitä saa käyttää, muuttaa ja jakaa vapaasti, kunhan tekijänoikeus- ja lisenssimerkintä säilyy.

**Data ja sisältö** eivät kuulu MIT-lisenssin piiriin, vaan niillä on lähteidensä lisenssit:

| Sisältö | Lisenssi |
|---|---|
| Palvelukartan ja kaupungin karttapalvelun aineistot (`data/kohteet.json`) | CC BY 4.0, Helsingin kaupunki |
| Wikipedia-tekstit (`data/kohteet.json`, kenttä `wikidata.wiki`) | CC BY-SA 4.0, Wikipedian kirjoittajat |
| Wikidata-tiedot | CC0 |
| Taideteosten kuvat (HAM, palvelukartta; repossa vain linkit) | vain ei-kaupallinen käyttö [palvelukartan käyttöehtojen](https://www.hel.fi/palvelukarttaws/restpages/) mukaan |
| Finnan ja Wikimedia Commonsin kuvat (haetaan selaimessa) | kuvakohtainen, näkyy kuvan alla |
| Leaflet-karttakirjasto (`vendor/leaflet`) | BSD-2-Clause, ks. `vendor/leaflet/LICENSE` |
