"""Phase 5, step 1: propose a lit_epoch slug for every Mass heading in toc.json -> epoch_map.md.
A PROPOSAL for the user to approve; writes nothing to the DB.

Each rule is "heading substring | slug". Slug forms:  x = reuse existing;  +x = new slug;
?x = needs a decision (reason after ;).  Headings with no rule are listed as UNMAPPED."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from sqlalchemy import text  # noqa: E402
from _db import engine  # noqa: E402

TEMPORALE = """
Dominica prima Adventus|ADV-I-01-1
Dominica secunda Adventus|ADV-I-02-1
Dominica tertia Adventus|ADV-I-03-1
Feria IV Quatuor Temp. Adventus|ADV-I-03-4
Feria VI Quatuor Temp. Adventus|ADV-I-03-6
Sabbato Quatuor Temp. Adventus|+ADV-I-03-7
Dominica quarta Adventus|ADV-II-01-1
In Vigilia Nativitatis|NAT-DAY-00-0-vigil
Ad Primam Missam|NAT-DAY-00-0-night
Ad Secundam Missam|NAT-DAY-00-0-dawn
Ad Tertiam Missam|NAT-DAY-00-0-day
S Stephani Protomartyris|st-stephen
S Joannis Apostoli et Evang|john-the-apostle
SS Innocentium|holy-innocents
S Thomae Episcopi et Martyris|thomas-becket
Dominica infra Octavam Nativitatis|+EF-NAT-OCT-SUN
De Octava Nativitatis Domini|?+EF-NAT-OCT-FER;Mass for the octave days, not a single date
S Silvestri I Papae|sylvester-i
In Circumcisione|NAT-OCT-02-0
In Vigilia Epiphaniae|NAT-EPI-00-0-vigil
In Epiphania Domini|NAT-EPI-00-0
Dominica infra Octavam Epiphaniae|+EF-EPI-01-1
Dominica II post Epiphaniam. In Festo|holy-name-of-jesus
Dominica II post Epiphaniam|+EF-EPI-02-1
Dominica III post Epiphaniam. Sanct|+holy-family-jesus-mary-joseph
Dominica III post Epiphaniam|+EF-EPI-03-1
Dom. IV, V et VI post Epiphaniam|?+EF-EPI-04-1;one Mass for three Sundays (04, 05, 06)
Dominica in Septuagesima|+EF-SEPT-01-1
Dominica in Sexagesima|+EF-SEPT-02-1
Dominica in Quinquagesima|+EF-SEPT-03-1
Feria Quaria Cinerum|TQ-LENT-00-4
Feria Quinta post Cineres|TQ-LENT-00-5
Feria Sexta post Cineres|TQ-LENT-00-6
"""
LENT_DAY = {"II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6}
WEEK = {"I": 1, "II": 2, "III": 3, "IV": 4}

LATER = """
Dominica de Passione|TQ-LENT-05-1
Dominica in Palmis|TQ-HOLYWEEK-00-1
Feria Secunda Majoris|TQ-HOLYWEEK-00-2
Feria Tertia Majoris|TQ-HOLYWEEK-00-3
Feria Quarta Majoris|TQ-HOLYWEEK-00-4
Feria Quinta in Coena|TQ-HOLYWEEK-00-5-supper
Feria Sexta in Parasceve|TQ-HOLYWEEK-00-6
Sabbato Sancto|PASC-OCT-01-1-vigil
Dominica Resurrectionis|PASC-OCT-01-1
Feria II post Pascha|PASC-OCT-01-2
Feria III post Pascha|PASC-OCT-01-3
Feria IV post Pascha|PASC-OCT-01-4
Feria V post Pascha|PASC-OCT-01-5
Feria VI post Pascha|PASC-OCT-01-6
Sabbato in Albis|PASC-OCT-01-7
Dominica in Albis|PASC-AD_ASC-02-1
Dominica II post Pascha|PASC-AD_ASC-03-1
Dominica III post Pascha. In Festo Patrocinii|+patronage-of-joseph
Dominica III post Pascha|PASC-AD_ASC-04-1
Dominica IV post Pascha|PASC-AD_ASC-05-1
Dominica V post Pascha|PASC-AD_ASC-06-1
In Litaniis|+EF-LITANIAE
In Vigilia Ascensionis|PASC-ASC-06-5-vigil
In Ascensione Domini|PASC-ASC-06-5
Dominica infra Octavam Ascensionis|PASC-POST_ASC-07-1
Sabbato in Vigilia Pentecostes|PASC-PENT-08-1-vigil
Dominica Pentecostes|PASC-PENT-08-1
Feria II post Pentecosten|+EF-PENT-OCT-2
Feria III post Pentecosten|+EF-PENT-OCT-3
Feria IV Quatuor Temp. Pentecostes|+EF-PENT-OCT-4
Feria V post Pentecosten|+EF-PENT-OCT-5
Feria VI Quatuor Temp. Pentecostes|+EF-PENT-OCT-6
Sabbato Quatuor Temp. Pentecostes|+EF-PENT-OCT-7
In Festo Sanctissimae Trinitatis|OT-FOL-00-1
In Festo Corporis Christi|OT-FOL-00-2
Dominica infra Octavam Corporis Christi|+EF-POSTPENT-02-1
In Festo Sacratissimi Cordis|OT-FOL-00-3
Feria IV Quatuor Temp. Septembris|+EF-EMBER-SEPT-4
Feria VI Quatuor Temp. Septembris|+EF-EMBER-SEPT-6
Sabbato Quatuor Temp. Septembris|+EF-EMBER-SEPT-7
"""

# Saints and fixed feasts: "substring|slug". Order matters (first hit wins).
SAINTS = """
Vigilia S Andreae|+andrew-vigil
Saturnini|+saturninus
S Andreae Apostoli|andrew-the-apostle
Bibianae|+bibiana
Francisci Xaverii|st-francis-xavier
Petri Chrysologi|peter-chrysologus
Barbarae|+barbara
Sabbae|sabbas-osb
S Nicolai Episcopi|nicholas
S Ambrosii|st-ambrose
Vigilia Immaculatae|+immaculate-conception-vigil
In Festo Immaculatae Conceptionis|immaculate-conception
Damasi|pope-damasus-i
Luciae Virginis|st-lucy
Octava Immaculatae|+immaculate-conception-octave
Eusebii Episcopi, Martyris|eusebius-of-vercelli
Vigilia S Thomae|+thomas-apostle-vigil
S Thomae Apostoli|st-thomas-apostle
Hilarii|hilary-of-poitiers
Felicis Presbyteri|+felix-of-nola
Pauli primi Eremitae|+paul-the-hermit
Mauri Abbatis|?maurus-and-placidus-osb;EF 15 Jan is Maurus alone
Marcelli I Papae|+marcellus-i
Antonii Abbatis|antony-of-egypt
Cathedrae S. Petri, qua Romae|?+chair-of-peter-rome;modern chair-of-peter is 22 Feb (EF Antioch)
Priscae|+prisca
Canuti|+canute
Marii, Marthae|+marius-martha-and-companions
Fabiani|?+fabian-and-sebastian;modern has st-fabian and st-sebastian separately
Agnetis Virginis et Martyris|st-agnes
Vincentii et Anastasii|?+vincent-and-anastasius;modern st-vincent-of-saragossa is Vincent alone
Raymundi de Pennafort|raymond-penyafort
Emerentianae|+emerentiana
Timothei Episcopi|?+timothy;modern sts-timothy-and-titus is joint
Conversionis S Pauli|the-conversion-of-paul
Polycarpi|st-polycarp
Joannis Chrysostomi|st-john-chrysostom
Agnetis Virginis et Mart. (secundo)|+agnes-second
Francisci Salesii|francis-de-sales
Martinae|+martina
Petri Nolasco|+peter-nolasco
Ignatii Episcopi|ignatius-of-antioch
Purificationis|the-presentation-in-the-temple
Blasii|st-blaise
Andreae Corsini|+andrew-corsini
Agathae|st-agatha
S Titi|?+titus;modern sts-timothy-and-titus is joint
Dorotheae|+dorothy
Romualdi|st-romuald
Joannis de Matha|+john-of-matha
Cyrilli Episcopi Alexandrini|cyril-of-alexandria
Apolloniae|+apollonia
Scholasticae|st-scholastica
Apparitionis BMV|our-lady-of-lourdes
Septem Fundatorum|seven-founders-of-the-servite-order
Valentini|+valentine
Faustini et Jovitae|+faustinus-and-jovita
Simeonis|+simeon-of-jerusalem
Cathedra S Petri Antiochiae|?chair-of-peter;22 Feb, titled Antioch
Petri Damiani|peter-damian
Vigilia S Mathiae|+matthias-vigil
Mathiae Apostoli|matthias
Casimiri|casimir
Lucii I|+lucius-i
Thomae de Aquino|thomas-aquinas
Perpetuae|perpetua-and-felicity
Joannis de Deo|john-of-god
Franciscae Viduae|frances-of-rome
Quadraginta|+forty-martyrs
Gregorii I Papae|gregory-the-great
Patritii|patrick-of-ireland
Cyrilli Episcopi Hierosolymitani|cyril-of-jerusalem
In Festo S Joseph, Sponsi|st-joseph
Benedicti Abbatis|transitus-benedicti-osb
Annuntiationis|annunciation
Joannis Damasceni|st-john-damascene
Capistrano|john-of-capistrano
Septem Dolorum BMV|+seven-sorrows-passiontide
Francisci de Paula|francis-of-paola
Isidori|isidore
Vincentii Ferrerii|vincent-ferrer
Leonis I Papae|leo-the-great
Hermenegildi|+hermenegild
S Justini|justin-martyr
Tiburtii, Valeriani|+tiburtius-valerian-maximus
Aniceti|+anicetus
Anselmi|anselm-of-canterbury
Soteris|+soter-and-caius
Georgii|george
Fidelis|fidelis-of-sigmaringen
S Marci Evangelistae|st-mark
Cleti et Marcellini|+cletus-and-marcellinus
Pauli a Cruce|paul-of-the-cross
Vitalis Martyris|+vitalis
S Petri Martyris|+peter-of-verona
Catharinae Senensis|catherine-of-siena
Patrocinii S Joseph|+patronage-of-joseph
Philippi et Jacobi|philip-and-james
Athanasii|athanasius
Inventionis S Crucis|+finding-of-the-cross
Alexandri, Eventii|+alexander-eventius-theodulus-juvenal
Monicae|st-monica
Pii V.|pius-v
ante Portam Latinam|+john-before-the-latin-gate
Stanislai Episcopi|stanislaus
Apparitionae S Michaelis|+apparition-of-michael
Nazianzeni|?+gregory-nazianzen;modern is joint with Basil
Antonini|+antoninus
Gordiani|+gordian-and-epimachus
Nerei|?+nereus-achilleus-domitilla-pancras;modern has nereus-and-achilleus and pancras separately
Bonifatii Martyris|+boniface-of-tarsus
de la Salle|john-baptist-de-la-salle
Ubaldi|+ubald
Paschalis Baylon|+paschal-baylon
Venantii|+venantius
Petri Coelestini|celestine-v-osb
Pudentianae|+pudentiana
Bernardini|bernardine-of-siena
Gregorii VII|gregory-vii
Urbani I|+urban-i
Philippi Nerii|philip-neri
Eleutherii Papae|+eleutherius
Bedae|bede-the-venerable
Joannis I Papae|john-i
Augustini Episcopi, Confessoris et Ecclesiae|st-augustine
Augustini Episcopi, Confessoris|augustine-of-canterbury
Pazzis|mary-magdelene-de-pazzi
Felicis I|+felix-i
Angelae Mericiae|angela-merici
Petronillae|+petronilla
Marcellini, Petri et Erasmi|?+marcellinus-peter-erasmus;modern marcellinus-and-peter lacks Erasmus
Caracciolo|+francis-caracciolo
S Bonifatii Episcopi|st-boniface
Norberti|st-norbert
Primi et Feliciani|+primus-and-felician
Margaritae Reginae|margaret-of-scotland
Barnabae|st-barnabas
Facundo|+john-of-sahagun
Basilidis|+basilides-and-companions
Antonii de Padua|anthony-of-padua
S Basilii|basil-the-great
Viti, Modesti|+vitus-modestus-crescentia
Marci et Marcelliani|+mark-and-marcellian
Julianae|+juliana-falconieri
Gervasii|+gervase-and-protase
Silverii|+silverius
Aloisii|aloysius-gonzaga
Paulini|st-paulinus-of-nola
Vigilia S Joannis Baptistae|nativity-john-baptist-vigil
In Octava Nativ. S Joannis|+nativity-john-baptist-octave
In Festo Nativit. S Joannis|nativity-john-baptist
Gulielmi|+william-of-vercelli
Joannis et Pauli|+john-and-paul-martyrs
Leonis II|+leo-ii
Vigilia SS Apostolorum Petri|ss-peter-paul-vigil
Festo Sanctorum Apostolorum Petri|ss-peter-paul
Commemoratione S Pauli|+commemoration-of-paul
Pretiosissimi Sanguinis DNJC|+precious-blood
Visitationis|the-visitation-of-mary
Processi|+processus-and-martinian
Infra Octavam SS Apost|+ss-peter-paul-within-octave
Zaccaria|anthony-mary-zaccaria
In Octava SS Apost|+ss-peter-paul-octave
Cyrilli et Methodii|cyril-and-methodius
Elisabeth Reginae|elizabeth-of-portugal
Septem Fratrum|+seven-brothers-rufina-secunda
S Pii I Papae|+pius-i
Gualberti|john-gualbert-osb
Naboris et Felicis|+nabor-and-felix
Anacleti|+anacletus
Bonaventurae|st-bonaventure
Henrici|st-henry-ii
Carmelo|our-lady-of-mt-carmel
S Alexii|+alexius
Camilli|camillus-de-lellis
Symphorosae|+symphorosa-and-sons
Vincentio a Paulo|st-vincent-de-paul
Vincentii a Paulo|st-vincent-de-paul
Hieronymi Aemiliani|jerome-emiliani
Margaritae Virg|+margaret-of-antioch
Praxedis|+praxedes
Magdalenae Paenitentis|mary-magdalene
Apollinaris|apollinaris
Liborii|+liborius
Vigilia S Jacobi|+james-vigil
Sancti Jacobi Apostoli|james-the-greater
Christophori|+christopher
S Annae|?ann-and-joachim;modern is joint, EF 26 Jul is Anne alone
Pantaleonis|+pantaleon
Nazarii et Celsi|+nazarius-celsus-victor-innocent
Marthae Virginis|?sts-martha-mary-and-lazarus;EF is Martha alone
Felicis, Simplicii|+felix-simplicius-faustinus-beatrice
Abdon|+abdon-and-sennen
S Ignatii Confessoris|st-ignatius-loyola
ad Vincula|+peter-in-chains
Machabaeorum|+maccabees
Alphonsi|alphonsus-liguori
Stephani I|+stephen-i
Inventionis S Stephan|+finding-of-stephen
S Dominici|st-dominic
ad Nives|basilica-of-mary-major
Transfigurationis|transfiguration
Xysti|?sixtus-ii;EF includes Felicissimus and Agapitus
Cajetani|cajetan
Donati|+donatus
Cyriaci|+cyriacus-largus-smaragdus
Vigilia S Laurentii|+laurence-vigil
Romani Martyris|+romanus
In Octava S Laurentii|+laurence-octave
S Laurentii Martyris|st-laurence
Tiburtii et Susannae|+tiburtius-and-susanna
Clarae|st-clare-of-assisi
Hippolyti et Cassiani|+hippolytus-and-cassian
Vigilia Assumptionis|assumption-vigil
Eusebii Confessoris|+eusebius-confessor
In Octava Assumptionis|+assumption-octave
In Festo Assumptionis|assumption
S Joachim|?ann-and-joachim;EF Joachim alone, Sunday after the Assumption
Hyacinthi Confessoris|+hyacinth
Agapiti|+agapitus
Bernardi Abbatis|bernard-of-clairvaux
Chantal|st-jane-frances-de-chantal
Timothei, Hippolyti|+timothy-hippolytus-symphorian
Philippi Benitii|+philip-benizi
Vigilia S Bartholomaei|+bartholomew-vigil
S Bartholomaei|bartholomew
Ludovici|louis-king-of-france
Zephyrini|+zephyrinus
Calasanctii|joseph-calasanz
Hermetis|+hermes
Decollationis|beheading-of-john-the-baptist
Sabinae|+sabina
Rosae a S Maria|rose-of-lima
Felicis et Adaucti|+felix-and-adauctus
Raymundi Nonnati|+raymond-nonnatus
Aegidii|giles
Duodecim Fratrum|+twelve-brothers
Stephani Hungariae|stephen-of-hungary
Laurentii Justiniani|+laurence-justinian
Festo Nativitatis B. Mariae|the-nativity-of-mary
Hadriani|+hadrian
Sanctissimi Nominis BMV|holy-name-of-mary
Gorgonii|+gorgonius
Tolentino|+nicholas-of-tolentino
Proti|+protus-and-hyacinth
Exaltationis|holy-cross
Octava Nativitatis BMV|+nativity-of-mary-octave
Nicomedis|+nicomedes
Septem Dolorum B. Mariae|our-lady-of-sorrows
Cornelii|cornelius-and-cyprian
Euphemiae|+euphemia-lucy-geminian
Stigmatum|+stigmata-of-francis
Cupertino|+joseph-of-cupertino
Januarii|januarius-gennaro
Eustachii|+eustace-and-companions
Vigilia S Matthaei|+matthew-vigil
S Matthaei Apostoli|matthew
Villanova|+thomas-of-villanova
Mauritii|+maurice-and-companions
S Lini|+linus
Theclae|+thecla
Mercede|+our-lady-of-ransom
Cypriani et Justinae|+cyprian-and-justina
Cosmae|sts-cosmas-and-damian
Wenceslai|st-wenceslaus
Dedicatione S Michaelis|archangels
Hieronymi Presbyteri|st-jerome
Rosarii|our-lady-of-the-rosary
Remigii|remigius-osb
Angelorum Custodum|guardian-angels
S Francisci Confessoris|francis-of-assisi
Placidi|?+placid-and-companions;modern OSB slug is Maurus and Placidus
Brunonis|st-bruno
Marci I Papae|+mark-pope
Sergii|+sergius-bacchus-marcellus-apuleius
Birgittae|bridget-of-sweden
Dionysii|denis-and-companions
Francisci Borgiae|+francis-borgia
Eduardi|+edward-the-confessor
Callisti|callistus-i
Teresiae|teresa-of-avila
Hedwigis|hedwig
S Lucae|luke
Sancti Lucae|luke
Alcantara|+peter-of-alcantara
Joannis Cantii|john-of-kanty
Hilarionis|+hilarion
Ursulae|+ursula-and-companions
Chrysanthi|+chrysanthus-and-daria
Evaristi|+evaristus
Vigilia SS Simonis|+simon-and-jude-vigil
SS Simonis et Judae|simon-and-jude
Vigilia Omnium Sanctorum|+all-saints-vigil
Festo Omnium Sanctorum|all-saints
Omnium Fidelium Defunctorum|all-souls-day
S Caroli|charles-borromeo
Vitalis et Agricolae|+vitalis-and-agricola
Octava Omnium Sanctorum|+all-saints-octave
Archibasilicae|lateran-basilica
S Theodori|+theodore-martyr
Avellini|+andrew-avellino
Tryphonis|+tryphon-respicius-nympha
S Martini Episcopi|martin-of-tours
S Mennae|+mennas
Martini I Papae|martin-i
Didaci|+didacus
Josaphat|st-josaphat-kuncevyv
Gertrudis|gertrude-the-great
Thaumaturgi|+gregory-thaumaturgus
Basilicarum SS Petri|basilicas-of-peter-and-paul
Elisabeth Viduae|elizabeth-of-hungary
Pontiani|?+pontian;modern is joint with Hippolytus
Felicis de Valois|+felix-of-valois
Praesentationis|presentation-of-mary
Caeciliae|st-cecilia
Clementis|clement-i
Felicitatis Martyris|+felicity-of-rome
a Cruce Confessoris|john-of-the-cross
Chrysogoni|+chrysogonus
Catharinae Virginis|catherine-of-alexandria
Silvestri Abbatis|silvester-abbot-osb
Petri Alexandrini|+peter-of-alexandria
"""

VOTIVE = """
Missa de Sanctissima Trinitate|+ef-votive-trinity
Pro Gratiarum Actione|pro-gratiis-deo-reddendis
Missa de Angelis|de-sanctis-angelis
Apostolis Petro et Paulo|+ef-votive-peter-and-paul
Missa de Spiritu Sancto|de-spiritu-sancto
Eucharistiae Sacramento|de-ss-ma-eucharistia
Missa de Sancta Cruce|+ef-votive-cross
Missa de Passione|+ef-votive-passion
Ab Adventu|de-beata-maria-virgine-adventus
A Nativ. Domini|de-beata-maria-virgine-nativitatis
A Purificatione|de-beata-maria-virgine-post-baptismatis
A Pascha usque|de-beata-maria-virgine-paschali
A Pentecoste usque|de-beata-maria-virgine-post-pentecosten-a
eligendo Summo|+ef-pro-eligendo-papa
Anniversario Electionis|+ef-anniversary-of-bishop
ad tollendum schisma|+ef-ad-tollendum-schisma
quacumque necessitate|pro-quacumque-necessitate
remissione peccatorum|pro-remissione-peccatorum
bene moriendi|ad-postulandam-gratiam-bene-moriendi
contra paganos|+ef-contra-paganos
tempore belli|tempore-belli-vel-eversionis
pro pace|pro-pace-et-iustitia-servanda
pestilentiae|+ef-tempore-pestilentiae
pro infirmis|pro-infirmis
peregrinantibus|+ef-pro-peregrinantibus
pro Sponso|pro-sponsis
Fidei Propagatione|pro-evangelizatione-populorum
"""


def rules(block):
    return [line.split("|", 1) for line in block.strip().splitlines()]


def lent(title):
    m = re.match(r"Dominica (I|II|III|IV) in Quadragesima", title)
    if m:
        return f"TQ-LENT-0{WEEK[m[1]]}-1"
    m = re.match(r"(?:Feria (II|III|IV|V|VI)|(Sabbato))(?: Quatuor Temporum Quadrag| post Dom\. (I|II|III|IV) Quad)", title)
    if m:
        day = 7 if m[2] else LENT_DAY[m[1]]
        return f"TQ-LENT-0{WEEK[m[3]] if m[3] else 1}-{day}"
    m = re.match(r"(?:Feria (II|III|IV|V|VI)) post Dom\. Passionis", title)
    if m:
        return f"TQ-LENT-05-{LENT_DAY[m[1]]}"
    return None


def after_pentecost(title):
    m = re.match(r"Dominica ([IVX]+) post Pentecosten", title)
    if not m:
        return None
    vals, n, prev = {"I": 1, "V": 5, "X": 10}, 0, 0
    for ch in reversed(m[1]):
        v = vals[ch]
        n, prev = (n - v if v < prev else n + v), v
    return f"+EF-POSTPENT-{n:02d}-1"


def main():
    entries = json.load(io.open(os.path.join(HERE, "toc.json"), encoding="utf-8"))["entries"]
    with engine().connect() as c:
        have = {s for (s,) in c.execute(text("SELECT slug FROM lit_epoch"))}
    temp = rules(TEMPORALE) + rules(LATER)
    sai, vot = rules(SAINTS), rules(VOTIVE)
    rows, section, parent_level = [], None, None
    for level, title, page in entries:
        if level == 1:
            section = title
            continue
        if section not in ("Proprium de Tempore", "Proprium Sanctorum", "Commune Sanctorum", "Missae Votivae"):
            continue
        if level == 2 and section in ("Proprium de Tempore", "Proprium Sanctorum"):
            continue  # season / month dividers
        if title in ("Ad Missam", "Ad Processionem", "Ad Mandatum", "Improperia", "In Nativitate Domini",
                     "Aliae Missae Votivae pro diversis rebus", "Missae Votivae per annum", "Missa de Sancta Maria",
                     "Missae Aliquibus in Locis Celebrandae") or title.startswith("Festa "):
            continue  # part of the heading above, or a divider
        slug = None
        if section == "Commune Sanctorum":
            slug = "+ef-com-" + str(sum(r[0] == "Commune Sanctorum" for r in rows) + 1).zfill(2)
        elif section == "Missae Votivae":
            if int(re.sub(r"\D", "", page)) >= 117 and "Fidei" not in title:
                slug = "?;'in some places' feast (appendix of local propers)"
            elif re.match(r"(Feria|Romae|Sabbato)", title):
                slug = "?;weekly votive: reuse the matching votive Mass above, by weekday"
            else:
                slug = next((s for k, s in vot if k in title), None)
        else:
            if section == "Proprium de Tempore":
                slug = next((s for k, s in temp if k in title), None) or lent(title) or after_pentecost(title)
            if section == "Proprium Sanctorum" or not slug:
                slug = next((s for k, s in sai if k in title), None) or next((s for k, s in temp if k in title), slug)
        rows.append((section, page, title, slug))

    out = {"reuse": [], "new": [], "decide": [], "unmapped": []}
    for section, page, title, slug in rows:
        if not slug:
            out["unmapped"].append((section, page, title, ""))
        elif slug.startswith("?"):
            s, _, why = slug[1:].partition(";")
            out["decide"].append((section, page, title, f"{s.lstrip('+') or '—'} — {why}"))
        elif slug.startswith("+"):
            if slug[1:] in have:
                sys.exit(f"{title}: {slug[1:]} marked new but exists")
            out["new"].append((section, page, title, slug[1:]))
        else:
            if slug not in have:
                sys.exit(f"{title}: {slug} marked reuse but not in lit_epoch")
            out["reuse"].append((section, page, title, slug))

    md = ["# GR08 heading → lit_epoch slug (PROPOSAL, not yet approved)", "",
          "Made by `build_epoch_map.py` from `toc.json` (PDF outline; not yet checked heading by heading "
          "against the pages).", "",
          " · ".join(f"{k}: {len(v)}" for k, v in out.items()), ""]
    for key, head in (("decide", "Needs a decision"), ("unmapped", "Unmapped"), ("new", "New slugs"),
                      ("reuse", "Reused slugs")):
        md += [f"## {head}", "", "| page | heading | slug |", "|---|---|---|"]
        md += [f"| {p} | {t} | {s} |" for _, p, t, s in out[key]] + [""]
    io.open(os.path.join(HERE, "epoch_map.md"), "w", encoding="utf-8").write("\n".join(md))
    print({k: len(v) for k, v in out.items()})
    for r in out["unmapped"]:
        print("UNMAPPED", r[1], r[2])
    dup = {}
    for r in out["reuse"] + out["new"]:
        dup.setdefault(r[3], []).append(f"{r[1]} {r[2]}")
    for k, v in dup.items():
        if len(v) > 1:
            print("SHARED", k, v)


if __name__ == "__main__":
    main()
