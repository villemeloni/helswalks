# Tekoälyn kirjoittamat opastekstit (suunnitelma, vaihe 5)

Sovellus lukee opastekstit tiedostosta `data/opastekstit.json`. Jos tiedostoa
ei ole, sovellus näyttää vain lähdetekstit. Tekstit kirjoitetaan etukäteen
(ei puhelimessa reaaliajassa), joten API-avaimia ei tarvita sovelluksessa.

## Muoto

```json
{
  "texts": {
    "art-22964": {
      "text": "Senaatintorin laidalla katseesi nousee Tuomiokirkon katolle…",
      "model": "Claude",
      "generated": "2027-01-15",
      "based_on": ["palvelukartta"],
      "reviewed_by": null
    }
  }
}
```

* Avain on kohteen `id` tiedostosta `data/kohteet.json`.
* `based_on` luettelee lähteet (kohteen `sources`-avaimet), joihin teksti perustuu.
  Sovellus näyttää lähteet aina tekstin yläpuolella.
* `reviewed_by` täytetään, kun ihminen on tarkistanut tekstin. Siihen asti
  sovellus merkitsee tekstin "ei vielä ihmisen tarkistama".

## Säännöt tekstin kirjoittajalle (Claude)

1. Käytä vain kohteen `facts`-tekstejä. Älä lisää vuosilukuja, nimiä tai tapahtumia.
2. Saa kertoa, mihin paikalla kannattaa katsoa, ja yhdistää kohteita toisiinsa.
3. 3–5 lausetta, ääneen luettavaa suomea, ei markdownia.
