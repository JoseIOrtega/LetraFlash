from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "app" / "api" / "data"
OUT_PATH = DATA_DIR / "palabras_4.txt"
SIGLAS_PATH = DATA_DIR / "siglas_4.txt"

# Núcleo curado de 4 letras en español (sustantivos, verbos conjugados, adjetivos, etc.)
BASE_WORDS = {
    "ABAD", "ABAN", "ABAR", "ABRA", "ABRE", "ABRI", "ABRO", "ACRE", "ACTA", "ACTO",
    "ADAN", "AFAN", "AFIN", "AGIL", "AGRA", "AGUA", "AIRE", "AJAR", "AJEO", "ALAS",
    "ALBA", "ALBO", "ALCA", "ALCE", "ALFA", "ALGA", "ALGO", "ALMA", "ALMO", "ALTA",
    "ALTO", "ALUD", "ALZA", "ALZO", "AMAN", "AMAR", "AMAS", "AMEN", "AMOR", "ANCA",
    "ANDA", "ANDE", "ANDO", "ANEA", "ANIS", "ANSA", "ANTE", "APEO", "APIO", "APTA",
    "APTO", "ARAR", "ARAS", "ARCA", "ARCE", "ARCO", "ARDE", "ARDO", "AREA", "AREN",
    "ARMA", "ARME", "ARMO", "AROS", "ARPA", "ARTE", "ASAR", "ASAS", "ASCO", "ASEO",
    "ASIR", "ASMA", "ASNA", "ASNO", "ASPA", "ASTA", "ATAR", "ATAS", "ATEO", "ATOL",
    "ATUN", "AUCA", "AUGE", "AULA", "AURA", "AUTO", "AVAL", "AVEN", "AVER", "AVES",
    "AZAR", "AZOR", "AZUD", "AZUL", "AÑIL", "AÑOS",
    "BABA", "BACA", "BACO", "BAGA", "BAJA", "BAJE", "BAJO", "BALA", "BALE", "BALO",
    "BANO", "BARO", "BASA", "BASE", "BASO", "BATA", "BATE", "BATO", "BAUL", "BAYA",
    "BAYO", "BAZA", "BAZO", "BAÑA", "BAÑE", "BAÑO", "BEBA", "BEBE", "BEBI", "BEBO",
    "BECA", "BESA", "BESE", "BESO", "BETA", "BICI", "BIEN", "BIGA", "BISA",
    "BLOC", "BOBA", "BOBO", "BOCA", "BODA", "BODE", "BOFE", "BOFO", "BOGA",
    "BOLA", "BOLO", "BOTA", "BOTE", "BOTO", "BOYA", "BOZO", "BREA", "BRIO", "BRUT",
    "BUCO", "BUDA", "BUEN", "BUEY", "BUFA", "BUFE", "BUFO", "BUHO", "BUJE", "BULA",
    "BULO", "BURO", "BUZO",
    "CABE", "CABO", "CACA", "CACO", "CADA", "CADI", "CAEN", "CAER", "CAFE", "CAGA",
    "CAGO", "CAJA", "CALA", "CALE", "CALO", "CAMA", "CAME", "CANA", "CANO", "CAOS",
    "CAPA", "CAPE", "CAPO", "CARA", "CARO", "CASA", "CASE", "CASI", "CASO", "CATA",
    "CATE", "CATO", "CAVA", "CAVE", "CAVO", "CAYO", "CAZA", "CAZO", "CAÑA", "CAÑO",
    "CEBA", "CEBO", "CECA", "CEDA", "CEDE", "CEDI", "CEDO", "CEJA", "CELO", "CENA",
    "CENE", "CENO", "CEPA", "CEPO", "CERA", "CERO", "CESA", "CESE", "CEÑO", "CHAL",
    "CHAO", "CHEF", "CHIC", "CIAN", "CIEN", "CIMA", "CINE", "CITA", "CITE", "CITO",
    "CLAN", "CLIC", "CLIP", "CLON", "CLUB", "COCA", "COCO", "CODA", "CODO", "COGE",
    "COGI", "COJA", "COJE", "COJO", "COLA", "COLE", "COLO", "COMA", "COME", "COMI",
    "COMO", "CONO", "COPA", "COPO", "CORA", "CORO", "COSA", "COSE", "COSO", "COTA",
    "COTO", "COVA", "COÑA", "COÑO", "CRAC", "CREA", "CREE", "CREI", "CREO", "CRIA",
    "CRIE", "CRIN", "CRIO", "CRUZ", "CUAL", "CUAN", "CUBA", "CUBO", "CUCA", "CUCO",
    "CUES", "CUJA", "CULO", "CUNA", "CUPE", "CUPO", "CURA", "CURE", "CURO", "CUYA",
    "CUYO", "CUÑA", "CUÑO",
    "DABA", "DACA", "DADA", "DADE", "DADO", "DAGA", "DALA", "DALE", "DALO", "DAMA",
    "DAME", "DANA", "DANO", "DATA", "DATE", "DATO", "DAÑA", "DAÑE", "DAÑO", "DEBA",
    "DEBE", "DEBI", "DEBO", "DEDE", "DEDO", "DEJA", "DEJE", "DEJO", "DELE", "DELO",
    "DEMO", "DENT", "DESE", "DIAS", "DICE", "DIEZ", "DIGA", "DIGO", "DIJE", "DIJO",
    "DILA", "DILE", "DILO", "DIMA", "DIME", "DINA", "DIRA", "DIRE", "DIVA", "DIVO",
    "DOCA", "DOCE", "DODO", "DOMA", "DOMO", "DONA", "DONE", "DONO", "DORA", "DOTE",
    "DOÑA", "DRAG", "DRON", "DUAL", "DUCE", "DUDA", "DUDE", "DUDO", "DUJO", "DUKE",
    "DULA", "DUNA", "DURA", "DURE", "DURO",
    "EBRO", "ECHA", "ECHE", "ECHO", "ECOS", "EDAD", "EDIL", "EDIT", "EJES", "ELFO",
    "ELLA", "ELLE", "ELLO", "EMIR", "ENDE", "ENTE", "ENTO", "EPOS", "ERAS", "ERES",
    "ERGO", "ERIA", "ERIO", "EROS", "ERRE", "ERRO", "ESAS", "ESCA", "ESOS", "ESTA",
    "ESTE", "ESTO", "ETER", "EURO", "EXPO",
    "FACA", "FADO", "FAJA", "FAJO", "FALA", "FALO", "FAMA", "FANE", "FANO", "FARO",
    "FASE", "FATO", "FEAS", "FEMA", "FEOS", "FERN", "FETO", "FIAR", "FIAS", "FIEL",
    "FIGO", "FIJA", "FIJE", "FIJO", "FILA", "FILE", "FILO", "FINA", "FINO", "FITO",
    "FLAN", "FLOR", "FLUI", "FLUX", "FOCA", "FOCO", "FOFO", "FOJA", "FOJO", "FONO",
    "FORO", "FOSA", "FOSO", "FOTO", "FRAC", "FRAY", "FRIA", "FRIO", "FUCO", "FUEL",
    "FUGA", "FUGO", "FUIR", "FUMA", "FUME", "FUMO", "FURI", "FUSA",
    "GAFE", "GAFO", "GAGA", "GAJO", "GALA", "GALE", "GALO", "GAMA", "GAMO", "GANA",
    "GANE", "GANO", "GASA", "GATA", "GATO", "GAYA", "GAYO", "GAZA", "GAZO", "GEMA",
    "GENE", "GIBA", "GIGA", "GIME", "GIRA", "GIRE", "GIRO", "GITA", "GOCE", "GODO",
    "GOLA", "GOLD", "GOMA", "GOTA", "GOZA", "GOZO", "GRAN", "GRAO", "GRAS", "GRIS",
    "GROG", "GRUA", "GUAN", "GUAU", "GUAY", "GUEY", "GUIA", "GUIE", "GUIO", "GULA",
    "GURU",
    "HABA", "HACA", "HACE", "HADA", "HADO", "HAGA", "HAGO", "HALA", "HALO", "HATO",
    "HAYA", "HENO", "HERA", "HERI", "HERO", "HICE", "HIDE", "HIEL", "HIGA", "HIGO",
    "HIJA", "HIJO", "HILA", "HILE", "HILO", "HITO", "HIZE", "HIZO", "HOBO", "HOJA",
    "HOLA", "HOLE", "HOLI", "HOMO", "HONR", "HOYA", "HOYO", "HUBE", "HUBO", "HUIA",
    "HUID", "HUIR", "HUIS", "HULA", "HULE", "HUME", "HUMO", "HUNO", "HURA", "HUSO",
    "HUYA", "HUYE", "HUYO",
    "IBAS", "IBIS", "IDEA", "IDEM", "IDEO", "IDOL", "IGLU", "IJAR", "IMAN",
    "INCA", "INDO", "INTA", "IOTA", "IRAS", "IRGA", "IRIS", "IRMA", "IRON", "IROS",
    "IRSE", "ISLA", "ITEM", "IZAR",
    "JACA", "JADE", "JAEN", "JALA", "JALE", "JALO", "JAMA", "JANE", "JARA", "JARO",
    "JATA", "JATO", "JAVA", "JAYA", "JEFA", "JEFE", "JETA", "JIBA", "JIGA", "JIRA",
    "JOBO", "JODA", "JODE", "JODI", "JODO", "JOEL", "JOTA", "JOYA", "JOYO", "JUAN",
    "JUDA", "JUDI", "JUDO", "JUEZ", "JUGO", "JULI", "JULO", "JUNC", "JUNO", "JURA",
    "JURE", "JURO", "JUST", "JUTA",
    "KILO", "KIWI",
    "LACA", "LADA", "LADO", "LAGO", "LAJA", "LAMA", "LAME", "LANA", "LAPA", "LAPO",
    "LARA", "LASO", "LATA", "LATE", "LATO", "LAUD", "LAVA", "LAVE", "LAVO", "LAXO",
    "LAZO", "LEAL", "LEAS", "LEDA", "LEDO", "LEEN", "LEER", "LEFA", "LEGA", "LEGO",
    "LEIA", "LEJA", "LELA", "LELO", "LEMA", "LENA", "LENO", "LEON", "LEPE", "LERA",
    "LESA", "LESO", "LETO", "LEVA", "LEVE", "LEXO", "LEYO", "LEÑA", "LEÑO", "LICE",
    "LIDA", "LIDO", "LIGA", "LIJA", "LILA", "LIMA", "LIMO", "LINA", "LINE", "LINO",
    "LIOS", "LIRA", "LISA", "LISE", "LISO", "LIST", "LITA", "LIZA", "LIZO", "LIÑA",
    "LOAR", "LOBA", "LOBO", "LOCA", "LOCO", "LODO", "LOGO", "LOJA", "LOLA", "LOMA",
    "LOMO", "LONA", "LORA", "LORD", "LORE", "LORO", "LOSA", "LOTA", "LOTE", "LOTO",
    "LOZA", "LUAU", "LUCE", "LUCI", "LUDO", "LUGO", "LUIR", "LUIS", "LUJO", "LULA",
    "LUMA", "LUNA", "LUPA", "LUPO", "LUSO", "LUTO",
    "MACE", "MACO", "MAGA", "MAGO", "MAIZ", "MAJA", "MAJO", "MALA", "MALO", "MAMA",
    "MAME", "MAMO", "MANA", "MANI", "MANO", "MAPA", "MARA", "MARE", "MARO", "MASA",
    "MATA", "MATE", "MATO", "MAYA", "MAYO", "MAZA", "MAZO", "MAÑA", "MAÑO", "MEAR",
    "MECA", "MECE", "MECO", "MEDA", "MEDI", "MEDO", "MEGA", "MELA", "MEMA", "MEMO",
    "MENA", "MENU", "MERA", "MERE", "MERO", "MESA", "META", "METE", "METI", "METO",
    "MIAR", "MIAS", "MIAU", "MICA", "MICO", "MIDA", "MIDE", "MIDO", "MIEL", "MIGA",
    "MIGO", "MIJA", "MIJO", "MILA", "MILE", "MIMA", "MIME", "MIMO", "MINA", "MINE",
    "MINO", "MIOS", "MIRA", "MIRE", "MIRO", "MISA", "MISO", "MITA", "MITO", "MIZA",
    "MIZO", "MOCA", "MOCO", "MODA", "MODE", "MODO", "MOFA", "MOFO", "MOHO", "MOJA",
    "MOJE", "MOJO", "MOLA", "MOLE", "MOMO", "MONA", "MONO", "MORA", "MORE", "MORI",
    "MORO", "MOTA", "MOTE", "MOTO", "MOVE", "MOVI", "MOXA", "MOYA", "MOYO", "MOZA",
    "MOZO", "MOÑA", "MOÑO", "MUDA", "MUDE", "MUDO", "MUER", "MUES", "MUGA", "MUIR",
    "MULA", "MULO", "MUON", "MURO", "MUSA", "MUTA", "MUTE", "MUTO",
    "NABA", "NABO", "NACE", "NACI", "NADA", "NADE", "NADO", "NANA", "NANO", "NAPA",
    "NASA", "NATO", "NAVE", "NEGO", "NENA", "NENE", "NEON", "NEXO", "NIDO", "NILA",
    "NINA", "NINO", "NIPA", "NITA", "NIZA", "NIÑA", "NIÑO", "NOCA", "NODO", "NOEL",
    "NOMA", "NOMO", "NONA", "NONO", "NORA", "NOTA", "NOTE", "NOTO", "NOVA", "NUBE",
    "NUCA", "NUDO", "NUEZ", "NULA", "NULO", "NUÑO",
    "OBOE", "OBRA", "OBUS", "OCHO", "OCIO", "OCRE", "ODIA", "ODIE", "ODIN", "ODIO",
    "ODRE", "OGRO", "OIAN", "OIAS", "OIDA", "OIDO", "OIGA", "OIGO", "OIRA", "OIRE",
    "OJAL", "OJAR", "OJEO", "OJOS", "OLAS", "OLEA", "OLEO", "OLER", "OLGA", "OLIA",
    "OLIO", "OLLA", "OLMO", "OLOR", "OMBU", "ONDA", "ONDE", "ONZA", "OPAL", "OPEN",
    "OPIO", "OPON", "OPTO", "OPUS", "ORAL", "ORAR", "ORBE", "ORCA", "ORCO", "OREA",
    "ORLA", "ORTO", "OSAR", "OSAS", "OSCO", "OSEA", "OSEO", "OSOS", "OTEA", "OTRA",
    "OTRO", "OVAL", "OVAR", "OVNI", "OYEN", "OYES",
    "PACA", "PACE", "PACO", "PAGA", "PAGE", "PAGO", "PAIS", "PAJA", "PAJE", "PAJO",
    "PALA", "PALE", "PALO", "PANA", "PANO", "PAPA", "PAPE", "PAPO", "PARA", "PARE",
    "PARI", "PARO", "PASA", "PASE", "PASO", "PATA", "PATE", "PATO", "PAVA", "PAVO",
    "PAYO", "PAZO", "PAÑO", "PEAL", "PECA", "PECE", "PECO", "PEDI", "PEDO", "PEGA",
    "PEGO", "PEJE", "PELA", "PELE", "PELO", "PENA", "PENE", "PEON", "PEOR", "PEPA",
    "PEPE", "PERA", "PERO", "PESA", "PESE", "PESO", "PETA", "PETE", "PETO", "PEÑA",
    "PIAN", "PIAR", "PICA", "PICE", "PICO", "PIDA", "PIDE", "PIDO", "PIED", "PIEL",
    "PIES", "PIJA", "PIJO", "PILA", "PILE", "PINA", "PINO", "PION", "PIPA", "PIPI",
    "PIRA", "PIRO", "PISA", "PISE", "PISO", "PITA", "PITI", "PITO", "PIÑA", "PLAN",
    "PLUM", "POCA", "POCO", "PODA", "PODE", "PODO", "POGO", "POLA", "POLE", "POLO",
    "POMA", "POMO", "PONE", "PONI", "POPA", "PORO", "POSA", "POSE", "POSO", "POTE",
    "POYA", "POYO", "POZA", "POZO", "PROA", "PRUE", "PUAR", "PUAS", "PUDE", "PUDO",
    "PUES", "PUFA", "PUFO", "PUGA", "PUJA", "PUJE", "PUJO", "PUMA", "PUNA", "PUPA",
    "PURA", "PURE", "PURO", "PUSE", "PUSO", "PUYA", "PUÑO",
    "QUIA", "QUID", "QUIE", "QUIO",
    "RABA", "RABI", "RABO", "RAER", "RAFA", "RAGE", "RAID", "RAIL", "RAIZ", "RAJA",
    "RAJE", "RAJO", "RALA", "RALO", "RAMA", "RAME", "RAMO", "RANA", "RANO", "RAPA",
    "RAPE", "RAPO", "RARA", "RARO", "RASA", "RASE", "RASO", "RATA", "RATO", "RAUL",
    "RAYA", "RAYE", "RAYO", "RAZA", "RAÑA", "RAÑO", "REAL", "REBA", "RECE", "REIR",
    "REJA", "REJO", "RELE", "REMA", "REME", "REMO", "RENA", "RENO", "REOS", "REST",
    "RETA", "RETE", "RETO", "REZA", "REZO", "RIAN", "RIAS", "RICA", "RICO", "RIEL",
    "RIEN", "RIES", "RIFA", "RIFE", "RIGE", "RIMA", "RIME", "RIMO", "RINA", "RINO",
    "RIOS", "RISA", "RISO", "RITA", "RITO", "RIVA", "RIZA", "RIZO", "RIÑA", "ROBA",
    "ROBE", "ROBO", "ROCA", "ROCE", "RODA", "RODE", "RODO", "ROER", "ROGO", "ROJA",
    "ROJO", "ROLA", "ROLE", "ROLO", "ROMA", "ROPA", "ROSA", "ROSE", "ROSO", "ROTA",
    "ROTO", "ROYA", "ROYO", "ROZA", "ROZO", "ROÑA", "RUAN", "RUAR", "RUBE", "RUBI",
    "RUBO", "RUDA", "RUDO", "RUGE", "RUIN", "RULO", "RUMO", "RUNA", "RUSA", "RUSO",
    "RUTA",
    "SABA", "SABE", "SACA", "SACO", "SAGA", "SAIN", "SAKE", "SALA", "SALE", "SALI",
    "SALO", "SAMA", "SANA", "SANE", "SANO", "SAPA", "SAPO", "SARA", "SARI", "SATO",
    "SAUL", "SAUZ", "SAVE", "SAXO", "SAYA", "SAYO", "SAÑA", "SEBO", "SECA", "SECO",
    "SEDA", "SEDE", "SEEN", "SEER", "SEGA", "SEIS", "SEMI", "SENA", "SENO", "SEPA",
    "SERA", "SERE", "SESO", "SETA", "SETO", "SEXO", "SEÑA", "SIDA", "SIEN", "SIGA",
    "SIGO", "SILE", "SILO", "SIMA", "SINO", "SION", "SIRE", "SIRO", "SISA", "SITA",
    "SITO", "SOBA", "SOCA", "SODA", "SOEZ", "SOFA", "SOGA", "SOIS", "SOJA", "SOLA",
    "SOLE", "SOLO", "SOMA", "SOME", "SOMO", "SONA", "SONO", "SOPA", "SORA", "SORO",
    "SOSA", "SOSO", "SOTA", "SOTO", "SOYA", "SOÑE", "SOÑO", "SUBA", "SUBE", "SUBI",
    "SUBO", "SUDA", "SUDE", "SUDO", "SUFI", "SUMA", "SUME", "SUMO", "SUPE", "SUPO",
    "SURA", "SUSO", "SUYA", "SUYO",
    "TABA", "TABU", "TACA", "TACO", "TAFA", "TAJO", "TALA", "TALE", "TALO", "TAMA",
    "TAMO", "TANA", "TANO", "TAPA", "TAPE", "TAPO", "TARA", "TARE", "TARO", "TASA",
    "TASE", "TASO", "TATA", "TATO", "TAXI", "TAZA", "TECA", "TEJA", "TEJE", "TEJO",
    "TELA", "TELE", "TEMA", "TEME", "TEMI", "TEMO", "TENA", "TENE", "TENO", "TERA",
    "TERE", "TESO", "TEST", "TETA", "TETO", "TIAS", "TIBA", "TICA", "TICO", "TIFA",
    "TIJA", "TILA", "TILE", "TILO", "TIME", "TIMO", "TINA", "TINO", "TIOS", "TIPA",
    "TIPO", "TIRA", "TIRE", "TIRO", "TITA", "TITO", "TIZA", "TIZO", "TIÑA", "TOAR",
    "TOBA", "TOCA", "TOCO", "TODA", "TODO", "TOFO", "TOFU", "TOGA", "TOJO", "TOLE",
    "TOMA", "TOME", "TOMO", "TONA", "TONO", "TOPA", "TOPE", "TOPO", "TORA", "TORO",
    "TOSA", "TOSE", "TOSO", "TOTO", "TOVA", "TOZA", "TOZO", "TRAB", "TRAE", "TRAN",
    "TRAS", "TREN", "TRES", "TRIA", "TRIO", "TROL", "TRON", "TUBA", "TUBE", "TUBO",
    "TUCA", "TUCO", "TUDA", "TUFO", "TUIT", "TUNA", "TUPA", "TUPE", "TURA", "TURN",
    "TUSA", "TUTE", "TUVE", "TUVO", "TUYA", "TUYO",
    "UBIO", "UBRE", "UDON", "UNAN", "UNAS", "UNEN", "UNES", "UNIA", "UNIO", "UNIR",
    "UNIT", "UNOS", "UNTO", "URBE", "URCA", "UREA", "URGE", "URNA", "USAD", "USAN",
    "USAR", "USAS", "USEN", "USES", "USOS", "UTIL", "UVAS", "UVEA", "UÑAS", "UÑIR",
    "VACA", "VADE", "VADO", "VAGA", "VAGO", "VAHO", "VAIS", "VALA", "VALE", "VALS",
    "VANA", "VANO", "VARA", "VASA", "VASO", "VATE", "VAYA", "VEAN", "VEAS", "VEDA",
    "VEGA", "VEIA", "VEIS", "VELA", "VELE", "VELO", "VEME", "VENA", "VENI", "VERA",
    "VERE", "VERO", "VETA", "VETE", "VETO", "VIAL", "VIAS", "VICE", "VIDA", "VIGA",
    "VILA", "VILO", "VINE", "VINO", "VIRA", "VIRE", "VIRO", "VISA", "VISO", "VITA",
    "VIVA", "VIVE", "VIVI", "VIVO", "VIÑA", "VOLE", "VOLO", "VOLT", "VOTA", "VOTE",
    "VOTO", "VUDU",
    "YACA", "YACE", "YAGO", "YATE", "YAYA", "YAYO", "YEMA", "YERO", "YESO", "YETI",
    "YODO", "YOGA", "YOGI", "YUAN", "YUCA", "YUDO", "YUGO", "YUSO", "YUTE",
    "ZAGA", "ZALE", "ZAPA", "ZARA", "ZATA", "ZEDA", "ZERO", "ZETA", "ZINC", "ZOCO",
    "ZOLA", "ZOMA", "ZONA", "ZOOM", "ZOPO", "ZORA", "ZOTE", "ZUDA", "ZULU", "ZUMO",
    "ÑAME", "ÑOÑO",
}

# Siglas curadas de 4 letras (amplíalas en app/api/data/siglas_4.txt)
DEFAULT_SIGLAS = {
    "ADSL", "AIDS", "ARPA", "ASAP", "AWAC", "CCTV", "CDAD", "CERN", "CIAO", "CITES",
    "COAI", "COEN", "DARPA", "DANE", "DPTO", "EEUU", "EFTA", "EMBO", "EPAE", "ESMA",
    "ESPN", "ETSI", "FAO", "FIFA", "FMI", "FOMC", "GEOS", "GNSS", "HMRC", "HTTP",
    "IEEE", "IETF", "IGAC", "IKEA", "IMSS", "IPAD", "IPOD", "ISBN", "ISDN", "ISSN",
    "ITER", "ITU", "LAN", "LDAP", "LIGO", "LISA", "LORA", "MACD", "MERC", "MHz",
    "MIPS", "MNCN", "MQTT", "NASA", "NATO", "NCIS", "NDVI", "NOAA", "NOOP", "NYPD",
    "OCDE", "OIEA", "OIT", "OMS", "ONGD", "OPEP", "OSCE", "OTAN", "OVNI", "P2P",
    "PACS", "PII", "PNUD", "POJO", "PSOE", "QRIS", "RAID", "RAM", "RCEP", "REST",
    "RFID", "RGBA", "RISC", "RNAS", "ROIC", "ROM", "RSS", "SADC", "SAAS", "SCADA",
    "SDK", "SEPA", "SETI", "SIMS", "SMTP", "SNMP", "SOAP", "SOCK", "SOPA", "SQL",
    "SRAM", "SSH", "SSL", "STEM", "SVG", "SWOT", "TCP", "TLS", "UART", "UBI",
    "UDP", "UEFA", "UI", "UNAS", "UNCTAD", "UNESCO", "UNHCR", "UNICEF", "UNIX", "UPS",
    "URI", "URL", "USB", "USDA", "USPS", "UUID", "VLAN", "VPN", "VRML", "W3C",
    "WAF", "WAN", "WASM", "WDSL", "WIFI", "WIPO", "WLAN", "WMA", "WPAN", "XBOX",
    "XHTML", "XML", "XMPP", "XSLT", "YAML", "YMCA", "ZERO",
}

# Ruido, interjecciones y anglicismos no adaptados que se bloquean por defecto
DENY = {
    "AAAH", "AANG", "AHHH", "AUDI", "BACK", "BOAT", "BOOK", "BOYS", "DOWN", "EASY",
    "EHHH", "FISH", "GIRL", "GOOD", "HAND", "HMMM", "IKEA", "KEEP", "LEGO", "LOVE",
    "MMMM", "NIKE", "NOOO", "OHHH", "OOOH", "SHHH", "SHOW", "SIII", "SONY", "STOP",
    "TREE", "UBER", "UHHH", "UMMM", "WEEK", "WIII", "WORD",
}

REPEATED_RUN = re.compile(r"(.)\1{2,}")


def normalize(word: str) -> str:
    w = word.strip().upper()
    out = []
    for ch in w:
        if ch == "Ñ":
            out.append(ch)
        else:
            dec = unicodedata.normalize("NFD", ch)
            out.append("".join(c for c in dec if unicodedata.category(c) != "Mn"))
    return "".join(out)


def is_valid_4_token(word: str) -> bool:
    w = normalize(word)
    if len(w) != 4 or REPEATED_RUN.search(w):
        return False
    return all((ch.isascii() and ch.isalpha()) or ch == "Ñ" for ch in w)


def load_external_siglas(path: Path) -> set[str]:
    if not path.exists():
        return set()
    lines = path.read_text(encoding="utf-8").splitlines()
    return {normalize(line) for line in lines if line.strip() and not line.strip().startswith("#")}


def main() -> None:
    siglas = set(DEFAULT_SIGLAS) | load_external_siglas(SIGLAS_PATH)
    cleaned_words = {w for w in (normalize(x) for x in BASE_WORDS) if is_valid_4_token(w) and w not in DENY}
    cleaned_siglas = {w for w in siglas if is_valid_4_token(w)}

    final_words = sorted(cleaned_words | cleaned_siglas)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(final_words) + "\n", encoding="utf-8")
    print(
        f"Generado {OUT_PATH}: {len(final_words)} entradas "
        f"({len(cleaned_words)} palabras + {len(cleaned_siglas)} siglas)."
    )


if __name__ == "__main__":
    main()