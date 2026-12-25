# Africa: Global Streetscapes cities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/africa/catalog.json) · [Source repository](https://github.com/portolan-mirrors/global-streetscapes) · [Report a problem](https://github.com/portolan-mirrors/global-streetscapes/issues) · [Hosting repository](https://source.coop/portolan-mirrors/global-streetscapes)

The 412,010 Global Streetscapes images in Africa, grouped by countries: 79 cities in all. Each city is one item whose data asset is a GeoParquet of its images. Read the [collection agent guide](../AGENTS.md) before you query.

| Entry | Images |
|---|---|
| [Algeria](algeria/README.md) | 7,475 |
| [Angola](angola/README.md) | 17,603 |
| [Benin](benin/README.md) | 3,302 |
| [Botswana](botswana/README.md) | 888 |
| [Burkina Faso](burkina-faso/README.md) | 1,138 |
| [Burundi](burundi/README.md) | 272 |
| [Cabo Verde](cabo-verde/README.md) | 93 |
| [Cameroon](cameroon/README.md) | 2,175 |
| [Central African Republic](central-african-republic/README.md) | 1,087 |
| [Chad](chad/README.md) | 121 |
| [Comoros](comoros/README.md) | 13,905 |
| [Congo (Brazzaville)](congo-brazzaville/README.md) | 347 |
| [Congo (Kinshasa)](congo-kinshasa/README.md) | 8,383 |
| [Côte d'Ivoire](cote-d-ivoire/README.md) | 11,202 |
| [Djibouti](djibouti/README.md) | 783 |
| [Egypt](egypt/README.md) | 2,414 |
| [Ethiopia](ethiopia/README.md) | 585 |
| [Ghana](ghana/README.md) | 8,073 |
| [Guinea](guinea/README.md) | 1,954 |
| [Guinea-Bissau](guinea-bissau/README.md) | 212 |
| [Kenya](kenya/README.md) | 4,094 |
| [Lesotho](lesotho/README.md) | 33,803 |
| [Liberia](liberia/README.md) | 5,233 |
| [Libya](libya/README.md) | 19,505 |
| [Malawi](malawi/README.md) | 510 |
| [Mali](mali/README.md) | 4,835 |
| [Mauritania](mauritania/README.md) | 2,371 |
| [Mauritius](mauritius/README.md) | 18,740 |
| [Mayotte](mayotte/README.md) | 14,264 |
| [Morocco](morocco/README.md) | 47,504 |
| [Mozambique](mozambique/README.md) | 1,220 |
| [Namibia](namibia/README.md) | 1,259 |
| [Niger](niger/README.md) | 1,430 |
| [Nigeria](nigeria/README.md) | 829 |
| [Rwanda](rwanda/README.md) | 1,010 |
| [Sao Tome And Principe](sao-tome-and-principe/README.md) | 2,759 |
| [Senegal](senegal/README.md) | 7,901 |
| [Seychelles](seychelles/README.md) | 170 |
| [Sierra Leone](sierra-leone/README.md) | 3,552 |
| [Somalia](somalia/README.md) | 363 |
| [South Africa](south-africa/README.md) | 54,849 |
| [South Sudan](south-sudan/README.md) | 199 |
| [Sudan](sudan/README.md) | 291 |
| [Swaziland](swaziland/README.md) | 78 |
| [Tanzania](tanzania/README.md) | 56,264 |
| [The Gambia](the-gambia/README.md) | 132 |
| [Togo](togo/README.md) | 2,119 |
| [Tunisia](tunisia/README.md) | 7,109 |
| [Uganda](uganda/README.md) | 31,609 |
| [Zambia](zambia/README.md) | 3,317 |
| [Zimbabwe](zimbabwe/README.md) | 2,679 |

The data browser opens each city from its row above. Item JSON sits in `<item-id>/<item-id>.json` below this folder; the GeoParquet is at `https://data.source.coop/portolan-mirrors/global-streetscapes/streetscapes/data/<item-id>.parquet`.

## License

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the publisher released Global Streetscapes. The images themselves are not in this mirror; they stay on [Mapillary](https://www.mapillary.com/) and [KartaView](https://kartaview.org/) under those platforms' terms.

## Provenance

Built from the [Global Streetscapes tables on Hugging Face](https://huggingface.co/datasets/NUS-UAL/global-streetscapes) by the [Urban Analytics Lab](https://ual.sg/), National University of Singapore. Grouping by continent, country and admin area uses the publisher's own `continent`, `country` and `admin_name` columns from `cities688.csv`. Last synced 2026-12-25T21:40:04Z. See the [collection README](../README.md).
