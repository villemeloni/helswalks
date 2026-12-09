# Idealista: uudet ominaisuudet

Keskusteluissa ja käyttäjäpalautteessa syntyneet ideat. Tila: **idea** (ei vielä päätetty), **sovittu** (tehdään), **odottaa** (riippuu jostain muusta), **tehty**.
Uusin ensin kunkin otsikon alla. Kun idea toteutetaan, merkitään tila ja PR.

## Sisältö ja kohteet

| Idea | Mistä | Tila | Huomioita |
|---|---|---|---|
| Sovellus myös Espoon alueelle | Työkaverin palaute (Teams) 9.12.2026 | idea | Palvelukartassa Espoosta vain 10 museota ja 3 kirkkoa, ei julkisia taideteoksia. Selvitettävä Espoon omat avoimet aineistot (julkinen taide, suojellut rakennukset). Wikidata, Wikipedia, Finna, Commons ja reititys toimivat sellaisinaan. |
| Lisää historiallisia kohteita Vanhankaupunginlahdelle ja Arabianrantaan (Helsingin perustamispaikka) | Käyttäjäpalaute 4.12.2026 | idea | Mahdolliset lähteet: Museoviraston muinaisjäännösrekisteri (esim. Vanhankaupungin kirkon raunio), Wikidatan historialliset paikat, palvelukartan muistomerkit ja -laatat. Selvitetään ensin, mitä löytyy. |
| "Lue lisää kirjastosta": kohteen aiheesta kertovat kirjat Helmet-kirjastoista, linkki saatavuuteen ja varaukseen | Ville 4.12.2026 ([HRI: Helmet-kirjastojen aineistoluettelot](https://hri.fi/data/fi/dataset/helmet-kirjastojen-aineistoluettelot)) | idea | Todennäköisesti helpoin Finnan asiasanahaulla (Helmet on Finnassa). Tarkistetaan ensin aineiston sisältö. |
| Rakennusten nimi Wikidatasta, kuvaus Wikipedian johdannosta, suojelumääräys tiiviisti avattavana | Ville 5.12.2026 (rakennusrekisterin teksti yksitoikkoista) | tehty | Wikipedia-teksti kaikille Wikidataan yhdistetyille kohteille, joilla on suomenkielinen artikkeli. |
| Lisää sisältöä rakennuksille, joilla ei ole Wikipedia-artikkelia | Ville 5.12.2026 | idea | Esim. Museoviraston rakennusperintörekisteri, Helsingin kaupunginmuseon rakennusinventoinnit. |
| Clauden kirjoittamat opastekstit (vaihe 5) | Alkuperäinen tavoite | sovittu | Paikka valmiina: `data/opastekstit.json`, ohje `docs/opastekstit.md`. Vain lähteiden faktat, ihminen tarkistaa. |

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
| "Yllätä minut": arvottu 30 min kierros arvotusta paikasta Helsingissä (vaihtoehto "nykyisestä lähtöpaikasta" poistettiin, jotta valintoja ei ole liikaa) | Ville 6.12.2026 | tehty | Arvonta vain paikoista, joiden lähellä on vähintään 5 kohdetta. Linkki joukkoliikennereittiin lähtöpaikkaan. |
| Arvoituskierros: kohteet paljastuvat yksi kerrallaan perillä | Keskustelu 6.12.2026 | idea | Jatkoa "Yllätä minut" -toiminnolle; navigointi valmiina pohjana. |
| Jo kävellyt kohteet muistiin ja uusien suosiminen | Keskustelu 6.12.2026 | idea | Puhelimen muistiin (localStorage). |
| Suunnitellut kierrokset tilastoihin: määrä, aika, lähtöpaikan tyyppi, teemat, kohteiden määrä | Ville 7.12.2026 | tehty | Kirjataan, kun valinnat ovat olleet muuttumatta 5 s, tai kävelyn aloituksessa tai jaossa. Ei sijainteja eikä osoitteita. |
| Käyttötilastot (GoatCounter, helswalks.goatcounter.com) ja kytkin omien käyntien poissulkemiseen | Ville 6.12.2026 | tehty | Nimettömät tapahtumat: kävelyn aloitus aikaluokittain, kierroksen jako, jaetun kierroksen avaus, palautelomakkeen avaus. |
| Kierroksen jakaminen linkkinä ("Jaa kierros") | Ville 5.12.2026 | tehty | Linkissä lähtöpaikka, aika ja kohteet järjestyksessä. Puhelimessa avautuu jakovalikko, muuten linkki kopioidaan. Omaa sijaintia jaettaessa kysytään vahvistus. |
| Tallennetut kierrokset listana sovelluksessa (ilman linkin tallentamista muualle) | Ville 5.12.2026 | idea | Tallennus puhelimen selaimeen (localStorage). |
| PWA: asennettavuus kotinäytölle, kuvake, toiminta heikossa verkossa | Alkuperäinen tavoite | idea | manifest, kuvake, service worker. |
| Päivitysilmoitus ja versionumero: sovellus huomaa uuden version ja tarjoaa "Päivitä nyt" -painiketta, alatunnisteessa versio ja "Tarkista päivitys" | Ville 5.12.2026 (kotinäytön sovellus ei päivittynyt) | tehty | Versio (`APP_VERSION` index.html:ssä) nostetaan jokaisen muutoksen yhteydessä. |
| "Aloita kävely" -painike myös kartan alle | Keskustelu | idea | |
| Reititys HSL:n Digitransitilla | Keskustelu | idea | Ilmainen, mutta vaatii rekisteröitymisen ja avaimen. Nykyinen FOSSGIS toimii. |
| Pyyntö Finnalle palvelinpuolen pääsystä (datan haku GitHubissa) | Keskustelu | idea | Nyt Finna-haku toimii vain selaimessa. |
