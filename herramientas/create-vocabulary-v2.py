"""Build the two reviewed vocabulary decks and their resumable German MP3s."""
import asyncio
import hashlib
import json
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
VOICE = 'de-DE-TanjaNeural'
RATE = '-10%'
NOUNS = '''
#01. Viajes y alojamiento
die Rezeption|recepción (del hotel)|Rezeptionen
das Taxi|taxi|Taxis
das Hotel|hotel|Hotels
das Hostel|albergue (alojamiento tipo hostel)|Hostels
das Terminal|terminal (de aeropuerto)|Terminals
die Fahrkarte|billete (de transporte)|Fahrkarten
das Visum|visado|Visa
der Pilot|piloto|Piloten
der Ausflug|excursión|Ausflüge
der Tourist|turista|Touristen
#02. Comida y cafetería
die Pizza|pizza|Pizzen
der Salat|ensalada|Salate
die Pasta|pasta (alimento)|
die Suppe|sopa|Suppen
das Sandwich|sándwich|Sandwiches
die Schokolade|chocolate|Schokoladen
der Joghurt|yogur|Joghurts
das Dessert|postre|Desserts
das Buffet|bufé|Buffets
das Omelett|tortilla francesa|Omeletts
#03. Casa y objetos
das Sofa|sofá|Sofas
die Lampe|lámpara|Lampen
der Balkon|balcón|Balkone
die Garage|garaje|Garagen
die Toilette|aseo|Toiletten
die Dusche|ducha|Duschen
die Matratze|colchón|Matratzen
die Vase|jarrón|Vasen
die Terrasse|terraza|Terrassen
das Kissen|cojín|Kissen
#04. Tecnología
der Computer|ordenador|Computer
das Passwort|contraseña|Passwörter
der Laptop|portátil|Laptops
das Internet|internet|
der Monitor|monitor|Monitore
das Tablet|tableta (dispositivo)|Tablets
die App|aplicación|Apps
die E-Mail|correo electrónico|E-Mails
das Kabel|cable|Kabel
das Mikrofon|micrófono|Mikrofone
#05. Trabajo y reuniones
das Team|equipo|Teams
das Projekt|proyecto|Projekte
die Firma|empresa|Firmen
die Industrie|industria|Industrien
der Geschäftsführer|gerente (de una empresa)|Geschäftsführer
der Job|empleo|Jobs
der Kollege|compañero de trabajo|Kollegen
die Karriere|carrera profesional|Karrieren
die Organisation|organización|Organisationen
die Konferenz|conferencia|Konferenzen
#06. Estudios y aprendizaje
der Kurs|curso|Kurse
das Diplom|diploma|Diplome
der Unterricht|clase (enseñanza)|
die Lektion|lección|Lektionen
der Text|texto|Texte
die Grammatik|gramática|Grammatiken
das Quiz|concurso de preguntas|Quiz
der Test|prueba|Tests
das Thema|tema|Themen
die Methode|método|Methoden
#07. Cultura y ocio
die Kamera|cámara|Kameras
das Konzert|concierto|Konzerte
das Museum|museo|Museen
die Musik|música|
das Theater|teatro|Theater
der Film|película|Filme
das Instrument|instrumento|Instrumente
die Galerie|galería|Galerien
das Festival|festival|Festivals
das Radio|radio (aparato)|Radios
#08. Salud
die Klinik|clínica|Kliniken
die Allergie|alergia|Allergien
die Medizin|medicina (disciplina)|
die Temperatur|temperatura|Temperaturen
die Tablette|pastilla|Tabletten
die Infektion|infección|Infektionen
das Virus|virus|Viren
die Operation|operación|Operationen
das Symptom|síntoma|Symptome
die Therapie|terapia|Therapien
#09. Deporte y ejercicio
der Sport|deporte|
das Training|entrenamiento|Trainings
das Tennis|tenis|
das Golf|golf|
der Basketball|baloncesto (deporte)|
der Volleyball|voleibol (deporte)|
das Yoga|yoga|
das Stadion|estadio|Stadien
die Medaille|medalla|Medaillen
der Fußball|fútbol (deporte)|
#10. Animales y plantas
die Rose|rosa|Rosen
der Tiger|tigre|Tiger
der Delfin|delfín|Delfine
der Elefant|elefante|Elefanten
der Leopard|leopardo|Leoparden
die Giraffe|jirafa|Giraffen
das Zebra|cebra|Zebras
der Gorilla|gorila|Gorillas
der Kaktus|cactus|Kakteen
die Palme|palmera|Palmen
'''
ADJECTIVES = '''
#01. Personas y carácter
kreativ|creativo
optimistisch|optimista
sympathisch|simpático
nervös|nervioso
tolerant|tolerante
sensibel|sensible
intelligent|inteligente
spontan|espontáneo
aktiv|activo
sozial|social
#02. Sabores y alimentos
frisch|fresco
salzig|salado
bitter|amargo
mild|suave
aromatisch|aromático
cremig|cremoso
scharf|picante
vegetarisch|vegetariano
vegan|vegano
reif|maduro
#03. Tecnología y formatos
digital|digital
analog|analógico
automatisch|automático
elektronisch|electrónico
elektrisch|eléctrico
mobil|móvil
interaktiv|interactivo
kompatibel|compatible
virtuell|virtual
dynamisch|dinámico
#04. Diseño y cualidades de los objetos
praktisch|práctico
stabil|estable
flexibel|flexible
kompakt|compacto
robust|robusto
bequem|cómodo
elastisch|elástico
elegant|elegante
modern|moderno
klassisch|clásico
#05. Opiniones y valoraciones
positiv|positivo
negativ|negativo
ideal|ideal
normal|normal
logisch|lógico
realistisch|realista
typisch|típico
perfekt|perfecto
akzeptabel|aceptable
korrekt|correcto
'''
CHANGES = [
    ('das Ticket', 'die Fahrkarte', 'billete de transporte', 'https://es.langenscheidt.com/espanol-aleman/billete'),
    ('die Tour', 'der Ausflug', 'excursión', 'https://es.langenscheidt.com/espanol-aleman/excursión'),
    ('der Manager', 'der Geschäftsführer', 'gerente de empresa', 'https://es.langenscheidt.com/espanol-aleman/gerente'),
    ('die Klasse', 'der Unterricht', 'clase como enseñanza, no grupo de alumnos', 'https://es.langenscheidt.com/espanol-aleman/clase'),
    ('pikant', 'scharf', 'picante, alimentos', 'https://es.langenscheidt.com/espanol-aleman/picante'),
    ('komfortabel', 'bequem', 'cómodo', 'https://es.langenscheidt.com/espanol-aleman/cómodo'),
]


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def audio_path(text):
    return 'audio/tanja-vocab-v2-' + hashlib.sha256(text.encode('utf-8')).hexdigest()[:24] + '.mp3'


def build(raw, deck_id, name, noun):
    words = []
    family = ''
    index = 0
    for line in raw.strip().splitlines():
        if line.startswith('#'):
            family = line[1:]
            index = 0
            continue
        index += 1
        values = line.split('|')
        de, es = values[:2]
        w = {'id': f'{deck_id}-{family[:2]}-{index:02}', 'family': family, 'de': de, 'es': es, 'audio': audio_path(de)}
        if noun:
            article, lemma = de.split(' ', 1)
            w.update(gender={'der': 'm', 'die': 'f', 'das': 'n'}[article], article=article, lemma=lemma)
            if values[2]:
                w['plural'] = 'die ' + values[2]
                w['audioPlural'] = audio_path(w['plural'])
            else:
                w['noUsualPlural'] = True
                w['es'] += ' · sin plural habitual en este sentido'
        words.append(w)
    return {'format': 'lexico-mazo', 'version': 1, 'deck': {'id': deck_id, 'name': name, 'status': 'active'},
            'audioVoice': VOICE, 'audioRate': RATE, 'words': words}


async def main():
    packs = [build(NOUNS, 'nouns-100-v2', '100 sustantivos v2', True), build(ADJECTIVES, 'adjectives-50', '50 adjetivos', False)]
    assert [len(p['words']) for p in packs] == [100, 50]
    jobs = {text: audio_path(text) for p in packs for w in p['words'] for text in [w['de']] + ([w['plural']] if w.get('plural') else [])}
    semaphore = asyncio.Semaphore(4)
    completed = 0
    async def generate(text, relative):
        nonlocal completed
        async with semaphore:
            dest = ROOT / relative
            if not dest.is_file() or dest.stat().st_size < 1000:
                temp = dest.with_suffix('.part')
                for attempt in range(4):
                    try:
                        await asyncio.wait_for(edge_tts.Communicate(text, VOICE, rate=RATE).save(str(temp)), timeout=45)
                        assert temp.stat().st_size > 1000
                        temp.replace(dest)
                        break
                    except Exception:
                        if attempt == 3:
                            raise
                        await asyncio.sleep(2 * (attempt + 1))
            completed += 1
            if completed % 20 == 0 or completed == len(jobs):
                print(f'Audio {completed}/{len(jobs)}', flush=True)
    await asyncio.gather(*(generate(t, p) for t, p in jobs.items()))
    for pack in packs:
        write(ROOT / 'decks' / (pack['deck']['id'] + '.json'), pack)
    catalog = json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))
    ids = {p['deck']['id'] for p in packs}
    catalog['items'] = [i for i in catalog['items'] if not (i['kind'] == 'deck' and i['id'] in ids)]
    for pack in packs:
        catalog['items'].append({'kind': 'deck', 'id': pack['deck']['id'], 'name': pack['deck']['name'],
            'description': 'Vocabulario revisado por temas, con audio alemán.' + (' Artículo, género y plurales de uso habitual.' if pack is packs[0] else ''),
            'file': 'decks/' + pack['deck']['id'] + '.json', 'words': len(pack['words']), 'version': 1})
    catalog['updated'] = '2026-11-29'
    write(ROOT / 'catalog.json', catalog)
    write(ROOT / 'herramientas/vocabulary-v2-review.json', {'reviewed': '2026-11-29', 'changes': [dict(zip(['before','after','reason','source'],c)) for c in CHANGES],
        'pluralSources': ['https://www.duden.de/rechtschreibung/Quiz','https://www.duden.de/rechtschreibung/Kaktus','https://www.duden.de/rechtschreibung/Pasta','https://www.duden.de/rechtschreibung/Passwort'],
        'provider': 'Microsoft Edge via edge-tts', 'voice': VOICE, 'rate': RATE,
        'audio': [{'text': t, 'file': f, 'bytes': (ROOT/f).stat().st_size, 'sha256': hashlib.sha256((ROOT/f).read_bytes()).hexdigest()} for t, f in sorted(jobs.items())]})
    print('Built two decks, 150 cards,', len(jobs), 'MP3 files.', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
