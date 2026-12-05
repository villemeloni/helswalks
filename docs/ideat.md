# Idealista: uudet ominaisuudet

Keskusteluissa ja käyttäjäpalautteessa syntyneet ideat. Tila: **idea** (ei vielä päätetty), **sovittu** (tehdään), **odottaa** (riippuu jostain muusta), **tehty**.
Uusin ensin kunkin otsikon alla. Kun idea toteutetaan, merkitään tila ja PR.

## Sisältö ja kohteet

| Idea | Mistä | Tila | Huomioita |
|---|---|---|---|
| Lisää historiallisia kohteita Vanhankaupunginlahdelle ja Arabianrantaan (Helsingin perustamispaikka) | Käyttäjäpalaute 4.12.2026 | idea | Mahdolliset lähteet: Museoviraston muinaisjäännösrekisteri (esim. Vanhankaupungin kirkon raunio), Wikidatan historialliset paikat, palvelukartan muistomerkit ja -laatat. Selvitetään ensin, mitä löytyy. |
| "Lue lisää kirjastosta": kohteen aiheesta kertovat kirjat Helmet-kirjastoista, linkki saatavuuteen ja varaukseen | Ville 4.12.2026 ([HRI: Helmet-kirjastojen aineistoluettelot](https://hri.fi/data/fi/dataset/helmet-kirjastojen-aineistoluettelot)) | idea | Todennäköisesti helpoin Finnan asiasanahaulla (Helmet on Finnassa). Tarkistetaan ensin aineiston sisältö. |
| Clauden kirjoittamat opastekstit (vaihe 5) | Alkuperäinen tavoite | sovittu | Paikka valmiina: `data/opastekstit.json`, ohje `docs/opastekstit.md`. Vain lähteiden faktat, ihminen tarkistaa. |

## Reitit ja teemat

| Idea | Mistä | Tila | Huomioita |
|---|---|---|---|
| "Yllätä minut": yksi painike, joka arpoo kierroksen ilman teemavalintoja | 2021 kokeilun alkuperäinen tavoite (jäi toteuttamatta), Ville 5.12.2026 | idea | Pidetään yksinkertaisena: käyttäjä antaa vain ajan, teemat ja kohteet arvotaan. Todennäköisesti helppo, koska reittilogiikka on jo valmiina. |
| Teemakävelyt: valmiit tai ajankohtaiset teemareitit, esim. Taiteiden yönä taidekohteesta toiseen | 2021 kokeilun jatkosuositukset ([Kokeilukiihdyttämö](https://kokeilukiihdyttamo.hel.fi/results/25)), Ville 5.12.2026 | idea | Voisi toteuttaa uutena teemana nykyisten rinnalle. Raportissa mainittiin myös museokorttikierrokset ja tunnettujen henkilöiden kävelyreitit. |

## Kuvat

| Idea | Mistä | Tila | Huomioita |
|---|---|---|---|
| Tarkistussivu: kohteen kuvaehdokkaat hyväksytään tai hylätään napautuksella, valinnat tallennetaan repoon | Kuvakattavuuden suunnitelma | idea | Aloitetaan keskustan ~150 kohteesta. Sama sivu voisi palvella myös opastekstien tarkistusta. |
| Taideteosten kuvat palvelukartasta (HAM) | Ville huomasi palvelukartan rajapinnan käyttöehdot 4.12.2026 | tehty | Käyttöehtojen mukaan veistosten ja julkisen taiteen kuvia saa käyttää ei-kaupallisesti. Kuva näkyy 470 taideteoksella, ja kuvan alla on merkintä "Vain ei-kaupallinen käyttö". Datassa kenttä `nonCommercial: true`, jotta kuvat on helppo suodattaa pois, jos käyttö joskus muuttuu kaupalliseksi. HAMilta ei enää tarvita erillistä lupaa. |
| Kuvauskampanja: puuttuvat kohteet valokuvataan ja kuvat julkaistaan Commonsissa avoimella lisenssillä | Kuvakattavuuden suunnitelma | idea | Esim. yhdessä Wikimedia Suomen kanssa. Kuvat tulevat sovellukseen automaattisesti Wikidatan kautta. |
| Finnan haun rajaus Helsingin kaupunginmuseon kuviin tai vapaasti käytettäviin kuviin | Kuvakattavuuden suunnitelma | odottaa | Kokeilut valmiina `finna-testi.html`:ssä (kohdat H–L); odottaa testin ajoa puhelimella. |
| Tiukempi kuvasääntö: "lähistöltä" löytyneet kuvat näytetään vain, jos kohteella ei ole omia kuvia | Keskustelu | idea | |

## Käytettävyys ja tekniikka

| Idea | Mistä | Tila | Huomioita |
|---|---|---|---|
| PWA: asennettavuus kotinäytölle, kuvake, toiminta heikossa verkossa | Alkuperäinen tavoite | idea | manifest, kuvake, service worker. |
| "Aloita kävely" -painike myös kartan alle; versionumero alatunnisteeseen | Keskustelu | idea | Auttaa näkemään, onko puhelimessa jo uusin versio. |
| Reititys HSL:n Digitransitilla | Keskustelu | idea | Ilmainen, mutta vaatii rekisteröitymisen ja avaimen. Nykyinen FOSSGIS toimii. |
| Pyyntö Finnalle palvelinpuolen pääsystä (datan haku GitHubissa) | Keskustelu | idea | Nyt Finna-haku toimii vain selaimessa. |
