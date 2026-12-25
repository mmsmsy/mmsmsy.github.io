#!/usr/bin/env python3
"""Make /es/, /fr/, /it/, /pl/ and /ru/ from the English pages.

The English pages are the source: edit them, add each new line to T, run
`python3 tools/translate.py`. It stops if a line has no translation. It also
puts the language links and hreflang tags into the English pages.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://mysiak.dev/"
PAGES = ["index.html"] + [f"{g}/{p}" for g in ("gridlock-courier", "geek-out-of-luck") for p in ("index.html", "privacy.html")]
LANGS = {"en": "English", "es": "Español", "fr": "Français", "it": "Italiano", "pl": "Polski", "ru": "Русский"}
# These images have text on them: each language has its own in img/<lang>/.
OWN_IMAGES = ("dd-menu3.webp", "dd-run2.webp", "ool-menu3.webp", "ool-2.webp")
# Text that is the same in every language.
SAME = {"Gridlock Courier", "Geek Out of Luck", "Mateusz Mysiak", "games@mysiak.dev", "Apache License 2.0", "FAQ", "."}

# The content of a block: English, Spanish, French, Italian, Polish, Russian.
T = [
 ("Mateusz Mysiak · Games", "Mateusz Mysiak · Juegos", "Mateusz Mysiak · Jeux", "Mateusz Mysiak · Giochi", "Mateusz Mysiak · Gry", "Mateusz Mysiak · Игры"),
 ("Small, original games for Android, with no ads, no purchases and no data collection.",
  "Juegos pequeños y originales para Android, sin anuncios, sin compras y sin recopilación de datos.",
  "De petits jeux originaux pour Android, sans publicité, sans achats et sans collecte de données.",
  "Piccoli giochi originali per Android, senza pubblicità, senza acquisti e senza raccolta di dati.",
  "Małe, oryginalne gry na Androida, bez reklam, bez zakupów i bez zbierania danych.",
  "Небольшие оригинальные игры для Android без рекламы, покупок и сбора данных."),
 ("Games for Android", "Juegos para Android", "Jeux pour Android", "Giochi per Android", "Gry na Androida", "Игры для Android"),
 ("Small, original games for Android phones and tablets. No ads, no in-app purchases, no permissions and no data collection. Both games are in English, Spanish, French, Italian, Polish and Russian.",
  "Juegos pequeños y originales para teléfonos y tabletas Android. Sin anuncios, sin compras en la aplicación, sin permisos y sin recopilación de datos. Los dos juegos están en inglés, español, francés, italiano, polaco y ruso.",
  "De petits jeux originaux pour téléphones et tablettes Android. Aucune publicité, aucun achat intégré, aucune autorisation et aucune collecte de données. Les deux jeux sont en anglais, espagnol, français, italien, polonais et russe.",
  "Piccoli giochi originali per telefoni e tablet Android. Nessuna pubblicità, nessun acquisto in-app, nessuna autorizzazione e nessuna raccolta di dati. Entrambi i giochi sono in inglese, spagnolo, francese, italiano, polacco e russo.",
  "Małe, oryginalne gry na telefony i tablety z Androidem. Bez reklam, bez zakupów w aplikacji, bez uprawnień i bez zbierania danych. Obie gry są po angielsku, hiszpańsku, francusku, włosku, polsku i rosyjsku.",
  "Небольшие оригинальные игры для телефонов и планшетов на Android. Без рекламы, без покупок в приложении, без разрешений и без сбора данных. Обе игры доступны на английском, испанском, французском, итальянском, польском и русском языках."),
 ("The highway is jammed and the van is stuck. The courier runs the parcel in on foot, and it must arrive in one piece.",
  "La autopista está atascada y la furgoneta no avanza. El mensajero lleva el paquete corriendo, y tiene que llegar de una pieza.",
  "L'autoroute est bloquée et le camion est coincé. Le coursier livre le colis en courant, et il doit arriver en un seul morceau.",
  "L'autostrada è bloccata e il furgone non si muove. Il corriere porta il pacco di corsa, e deve arrivare tutto intero.",
  "Autostrada stoi w korku, a dostawczak utknął. Kurier biegnie z paczką, która musi dotrzeć w jednym kawałku.",
  "Шоссе стоит в пробке, фургон застрял. Курьер бежит с посылкой, и она должна прибыть в целости."),
 ("An electric car runs flat in the desert. Walk 50 miles over twenty nights, and survive what comes out after dark.",
  "Un coche eléctrico se queda sin batería en el desierto. Camina 50 millas en veinte noches y sobrevive a lo que sale al anochecer.",
  "Une voiture électrique tombe à plat dans le désert. Marche 50 miles en vingt nuits et survis à ce qui sort à la nuit tombée.",
  "Un'auto elettrica si scarica nel deserto. Cammina per 50 miglia in venti notti e sopravvivi a ciò che esce col buio.",
  "Elektryczne auto rozładowuje się na pustyni. Przejdź 50 mil w dwadzieścia nocy i przetrwaj to, co wychodzi po zmroku.",
  "Электромобиль разрядился в пустыне. Пройди 50 миль за двадцать ночей и переживи то, что выходит с темнотой."),
 ("Get it on Google Play", "Consíguelo en Google Play", "Disponible sur Google Play", "Disponibile su Google Play", "Pobierz z Google Play", "Доступно в Google Play"),
 ("About", "Información", "À propos", "Informazioni", "Informacje", "О разработчике"),
 ("These games are made and published by <strong>Mateusz Mysiak</strong>, a sole proprietorship registered in Poland (CEIDG).",
  "Estos juegos los crea y publica <strong>Mateusz Mysiak</strong>, empresa individual registrada en Polonia (CEIDG).",
  "Ces jeux sont créés et publiés par <strong>Mateusz Mysiak</strong>, entreprise individuelle immatriculée en Pologne (CEIDG).",
  "Questi giochi sono creati e pubblicati da <strong>Mateusz Mysiak</strong>, ditta individuale registrata in Polonia (CEIDG).",
  "Te gry tworzy i wydaje <strong>Mateusz Mysiak</strong>, jednoosobowa działalność gospodarcza zarejestrowana w Polsce (CEIDG).",
  "Эти игры создаёт и издаёт <strong>Mateusz Mysiak</strong>, индивидуальное предприятие, зарегистрированное в Польше (CEIDG)."),
 ("How to play", "Cómo se juega", "Comment jouer", "Come si gioca", "Jak grać", "Как играть"),
 ("Facts", "Datos", "En bref", "In breve", "Fakty", "Факты"),
 # Gridlock Courier.
 ("Jump barriers, cows, trenches and tumbleweeds. Roll under signs and water mains. Go around rocks. Jump over parked cars or onto their roofs, and double-jump onto trucks.",
  "Salta barreras, vacas, zanjas y matojos rodantes. Rueda bajo las señales y las tuberías. Rodea las rocas. Salta sobre los coches aparcados o a sus techos, y sube a los camiones con un doble salto.",
  "Saute par-dessus les barrières, les vaches, les tranchées et les virevoltants. Roule sous les panneaux et les conduites d'eau. Contourne les rochers. Saute par-dessus les voitures garées ou sur leur toit, et monte sur les camions d'un double saut.",
  "Salta barriere, mucche, trincee e cespugli rotolanti. Rotola sotto i cartelli e le tubature. Aggira le rocce. Salta le auto parcheggiate o sui loro tetti, e sali sui camion con un doppio salto.",
  "Przeskakuj barierki, krowy, wykopy i toczące się krzaki. Przetaczaj się pod znakami i rurami. Omijaj skały. Przeskakuj zaparkowane auta albo wskakuj na ich dachy, a na ciężarówki wchodź podwójnym skokiem.",
  "Перепрыгивай барьеры, коров, траншеи и перекати-поле. Делай кувырок под знаками и трубами. Обегай камни. Прыгай через припаркованные машины или на их крыши, а на фуры забирайся двойным прыжком."),
 ("Why is my best score reset after 30 days?",
  "¿Por qué se borra mi récord a los 30 días?",
  "Pourquoi mon record est-il effacé au bout de 30 jours ?",
  "Perché il mio record si azzera dopo 30 giorni?",
  "Dlaczego mój rekord kasuje się po 30 dniach?",
  "Почему мой рекорд сбрасывается через 30 дней?"),
 ("To give you a reason to come back and find out if you still have it. A record says what you can do now. It is not a trophy from a year ago that you could not repeat today. Every new record starts a new 30 days.",
  "Para que tengas un motivo para volver y comprobar si sigues en forma. Un récord dice lo que puedes hacer ahora. No es un trofeo de hace un año que hoy no podrías repetir. Cada récord nuevo empieza otros 30 días.",
  "Pour te donner une raison de revenir et de voir si tu as toujours la main. Un record dit ce que tu sais faire maintenant. Ce n'est pas un trophée d'il y a un an que tu ne pourrais plus refaire aujourd'hui. Chaque nouveau record relance 30 jours.",
  "Per darti un motivo per tornare e vedere se ci sai ancora fare. Un record dice cosa sai fare adesso. Non è un trofeo di un anno fa che oggi non sapresti ripetere. Ogni nuovo record fa ripartire i 30 giorni.",
  "Żeby był powód wrócić i sprawdzić, czy nadal jesteś w formie. Rekord mówi, co potrafisz teraz. To nie trofeum sprzed roku, którego dziś nie da się powtórzyć. Każdy nowy rekord zaczyna kolejne 30 dni.",
  "Чтобы был повод вернуться и проверить, не потерял ли ты форму. Рекорд показывает, что ты можешь сейчас. Это не трофей годичной давности, который сегодня не повторить. Каждый новый рекорд начинает новые 30 дней."),
 ("Do I lose my rank and my moves too?",
  "¿Pierdo también mi rango y mis movimientos?",
  "Est-ce que je perds aussi mon rang et mes mouvements ?",
  "Perdo anche il grado e le mosse?",
  "Czy tracę też rangę i ruchy?",
  "Ранг и приёмы тоже пропадут?"),
 ("No. Only the best score is reset. Your meters, your rank and the moves you learned stay.",
  "No. Solo se borra el récord. Tus metros, tu rango y los movimientos aprendidos se quedan.",
  "Non. Seul le record est effacé. Tes mètres, ton rang et les mouvements appris restent.",
  "No. Si azzera solo il record. I tuoi metri, il tuo grado e le mosse imparate restano.",
  "Nie. Kasuje się tylko rekord. Metry, ranga i poznane ruchy zostają.",
  "Нет. Сбрасывается только рекорд. Твои метры, ранг и выученные приёмы остаются."),
 ("How do I get onto a truck?",
  "¿Cómo subo a un camión?",
  "Comment monter sur un camion ?",
  "Come salgo su un camion?",
  "Jak wejść na ciężarówkę?",
  "Как забраться на фуру?"),
 ("Double-jump, with the second jump near the top of the first, or jump from the roof of a parked car. Then run along the trailers.",
  "Con un doble salto, con el segundo cerca del punto más alto del primero, o saltando desde el techo de un coche aparcado. Luego corre por encima de los remolques.",
  "Fais un double saut, le second près du sommet du premier, ou saute depuis le toit d'une voiture garée. Cours ensuite sur les remorques.",
  "Con un doppio salto, il secondo vicino al punto più alto del primo, oppure saltando dal tetto di un'auto parcheggiata. Poi corri sui rimorchi.",
  "Podwójnym skokiem, z drugim skokiem blisko szczytu pierwszego, albo skokiem z dachu zaparkowanego auta. Potem biegnij po naczepach.",
  "Двойным прыжком, где второй прыжок делается у верхней точки первого, или с крыши припаркованной машины. Дальше беги по прицепам."),
 ("Why did that cow stop my jump?",
  "¿Por qué esa vaca ha parado mi salto?",
  "Pourquoi cette vache a-t-elle arrêté mon saut ?",
  "Perché quella mucca ha fermato il mio salto?",
  "Dlaczego ta krowa zatrzymała mój skok?",
  "Почему эта корова остановила мой прыжок?"),
 ("Flies bothered her, and she threw her head up. One jump clears a calm cow. A cow with flies takes a double jump, or a slide under her belly once you have learned it.",
  "Le molestaban las moscas y levantó la cabeza. Un salto basta para una vaca tranquila. Una vaca con moscas exige un doble salto, o deslizarte bajo su barriga cuando lo hayas aprendido.",
  "Des mouches l'embêtaient et elle a levé la tête. Un saut suffit pour une vache calme. Une vache entourée de mouches demande un double saut, ou une glissade sous son ventre quand tu l'as apprise.",
  "Le mosche la infastidivano e ha alzato la testa. Un salto basta per una mucca tranquilla. Una mucca con le mosche richiede un doppio salto, o una scivolata sotto la pancia quando l'hai imparata.",
  "Dokuczały jej muchy i podrzuciła łeb. Spokojną krowę przeskoczysz jednym skokiem. Krowa z muchami wymaga podwójnego skoku albo ślizgu pod brzuchem, gdy już go znasz.",
  "Её донимали мухи, и она вскинула голову. Спокойную корову берёт один прыжок. Корове с мухами нужен двойной прыжок или подкат под брюхом, когда ты его выучишь."),
 ("How do the flashlights work?",
  "¿Cómo funcionan las linternas?",
  "Comment marchent les lampes torches ?",
  "Come funzionano le torce?",
  "Jak działają latarki?",
  "Как работают фонарики?"),
 ("Run over a flashlight to pick it up. Its battery is random, and a full one lasts three quarters of a night. Tap the flashlight on the right of the screen to switch it on or off. You can carry five until the end of the run, so save them for the dark.",
  "Pasa por encima de una linterna para recogerla. Su batería es aleatoria, y una llena dura tres cuartos de la noche. Toca la linterna a la derecha de la pantalla para encenderla o apagarla. Puedes llevar cinco hasta el final de la carrera, así que guárdalas para la oscuridad.",
  "Passe sur une lampe pour la ramasser. Sa batterie est aléatoire, et une batterie pleine dure les trois quarts d'une nuit. Touche la lampe à droite de l'écran pour l'allumer ou l'éteindre. Tu peux en porter cinq jusqu'à la fin de la course, alors garde-les pour la nuit.",
  "Passa sopra una torcia per raccoglierla. La sua batteria è casuale, e una piena dura tre quarti di notte. Tocca la torcia a destra dello schermo per accenderla o spegnerla. Puoi portarne cinque fino alla fine della corsa, quindi conservale per il buio.",
  "Przebiegnij po latarce, żeby ją podnieść. Bateria jest losowa, a pełna starcza na trzy czwarte nocy. Dotknij latarki po prawej stronie ekranu, żeby ją włączyć lub wyłączyć. Możesz nieść pięć do końca biegu, więc oszczędzaj je na ciemność.",
  "Пробеги по фонарику, чтобы подобрать его. Заряд случайный, а полного хватает на три четверти ночи. Нажми на фонарик справа на экране, чтобы включить или выключить его. До конца забега можно нести пять, так что береги их для темноты."),
 ("Gridlock Courier: a three-lane runner on a desert highway for Android. No ads, no purchases, no data collection.",
  "Gridlock Courier: un juego de correr por tres carriles en una autopista del desierto, para Android. Sin anuncios, sin compras, sin recopilación de datos.",
  "Gridlock Courier : un jeu de course à pied sur trois voies d'une autoroute du désert, pour Android. Sans publicité, sans achats, sans collecte de données.",
  "Gridlock Courier: una corsa su tre corsie di un'autostrada nel deserto, per Android. Senza pubblicità, senza acquisti, senza raccolta di dati.",
  "Gridlock Courier: bieg po trzech pasach pustynnej autostrady, na Androida. Bez reklam, bez zakupów, bez zbierania danych.",
  "Gridlock Courier: раннер на трёх полосах шоссе в пустыне для Android. Без рекламы, покупок и сбора данных."),
 ("The desert highway is jammed for miles, and the delivery van is stuck. The courier takes the parcel and runs the rest of the way on foot. The parcel must arrive in one piece.",
  "La autopista del desierto está atascada durante millas y la furgoneta de reparto no avanza. El mensajero coge el paquete y hace el resto del camino corriendo. El paquete tiene que llegar de una pieza.",
  "L'autoroute du désert est bloquée sur des miles et le camion de livraison est coincé. Le coursier prend le colis et fait le reste du chemin en courant. Le colis doit arriver en un seul morceau.",
  "L'autostrada nel deserto è bloccata per miglia e il furgone delle consegne non si muove. Il corriere prende il pacco e fa il resto della strada di corsa. Il pacco deve arrivare tutto intero.",
  "Pustynna autostrada stoi w korku na wiele mil, a dostawczak utknął. Kurier bierze paczkę i resztę drogi pokonuje biegiem. Paczka musi dotrzeć w jednym kawałku.",
  "Шоссе в пустыне на много миль стоит в пробке, фургон доставки застрял. Курьер берёт посылку и остаток пути бежит. Посылка должна прибыть в целости."),
 ("Tap or swipe up to jump. Swipe down to roll. Swipe left or right to change lanes.",
  "Toca o desliza hacia arriba para saltar. Desliza hacia abajo para rodar. Desliza a izquierda o derecha para cambiar de carril.",
  "Touche l'écran ou glisse vers le haut pour sauter. Glisse vers le bas pour rouler. Glisse à gauche ou à droite pour changer de voie.",
  "Tocca o scorri verso l'alto per saltare. Scorri verso il basso per rotolare. Scorri a sinistra o a destra per cambiare corsia.",
  "Dotknij ekranu lub przesuń palcem w górę, by skoczyć. Przesuń w dół, by się przetoczyć. Przesuń w lewo lub w prawo, by zmienić pas.",
  "Нажми на экран или проведи вверх, чтобы прыгнуть. Проведи вниз, чтобы сделать кувырок. Проведи влево или вправо, чтобы сменить полосу."),
 ("The three boxes at the top left are your lives. Every hit costs one and dents the parcel for good. The third hit ends the run.",
  "Las tres cajas de arriba a la izquierda son tus vidas. Cada golpe te quita una y abolla el paquete para siempre. El tercero acaba la partida.",
  "Les trois boîtes en haut à gauche sont tes vies. Chaque choc t'en coûte une et cabosse le colis pour de bon. Le troisième met fin à la partie.",
  "Le tre scatole in alto a sinistra sono le tue vite. Ogni urto te ne costa una e ammacca il pacco per sempre. Il terzo chiude la partita.",
  "Trzy pudełka w lewym górnym rogu to twoje życia. Każde uderzenie zabiera jedno i na dobre wgniata paczkę. Trzecie kończy bieg.",
  "Три коробки слева вверху - это твои жизни. Каждый удар отнимает одну и оставляет на посылке вмятину навсегда. Третий заканчивает забег."),
 ("Stunts build a score multiplier. The meters you run over all runs earn ranks, and each rank teaches a new move.",
  "Las acrobacias aumentan el multiplicador de puntos. Los metros de todas las partidas te hacen subir de rango, y cada rango enseña un movimiento nuevo.",
  "Les acrobaties augmentent le multiplicateur de score. Les mètres parcourus dans toutes tes parties te font monter en rang, et chaque rang apprend un nouveau mouvement.",
  "Le acrobazie aumentano il moltiplicatore del punteggio. I metri percorsi in tutte le partite ti fanno salire di grado, e ogni grado insegna una nuova mossa.",
  "Akrobacje zwiększają mnożnik wyniku. Metry ze wszystkich biegów dają kolejne rangi, a każda ranga uczy nowego ruchu.",
  "Трюки увеличивают множитель счёта. Метры всех забегов повышают ранг, а каждый ранг открывает новый приём."),
 ("For Android 7.0 and newer, phones and tablets. About 2 MB.", "Para Android 7.0 y posteriores, teléfonos y tabletas. Unos 2 MB.", "Pour Android 7.0 et versions ultérieures, téléphones et tablettes. Environ 2 Mo.", "Per Android 7.0 e versioni successive, telefoni e tablet. Circa 2 MB.", "Na Androida 7.0 i nowszego, telefony i tablety. Około 2 MB.", "Для Android 7.0 и новее, телефоны и планшеты. Около 2 МБ."),
 ("Languages: English, Spanish, French, Italian, Polish and Russian. The game starts in your phone's language, and a button on the start screen changes it.",
  "Idiomas: inglés, español, francés, italiano, polaco y ruso. El juego empieza en el idioma de tu teléfono, y un botón en la pantalla de inicio lo cambia.",
  "Langues : anglais, espagnol, français, italien, polonais et russe. Le jeu démarre dans la langue de ton téléphone, et un bouton sur l'écran d'accueil permet d'en changer.",
  "Lingue: inglese, spagnolo, francese, italiano, polacco e russo. Il gioco parte nella lingua del tuo telefono, e un pulsante nella schermata iniziale la cambia.",
  "Języki: angielski, hiszpański, francuski, włoski, polski i rosyjski. Gra uruchamia się w języku telefonu, a przycisk na ekranie startowym go zmienia.",
  "Языки: английский, испанский, французский, итальянский, польский и русский. Игра запускается на языке телефона, а кнопка на начальном экране его меняет."),
 ('No ads, no in-app purchases, no permissions, no network access. <a href="privacy.html">Privacy policy</a>',
  'Sin anuncios, sin compras en la aplicación, sin permisos, sin acceso a la red. <a href="privacy.html">Política de privacidad</a>',
  'Aucune publicité, aucun achat intégré, aucune autorisation, aucun accès au réseau. <a href="privacy.html">Politique de confidentialité</a>',
  'Nessuna pubblicità, nessun acquisto in-app, nessuna autorizzazione, nessun accesso alla rete. <a href="privacy.html">Informativa sulla privacy</a>',
  'Bez reklam, bez zakupów w aplikacji, bez uprawnień, bez dostępu do sieci. <a href="privacy.html">Polityka prywatności</a>',
  'Без рекламы, без покупок в приложении, без разрешений, без доступа к сети. <a href="privacy.html">Политика конфиденциальности</a>'),
 # Geek Out of Luck.
 ("Geek Out of Luck: walk 50 miles of desert road at night on Android. No ads, no purchases, no data collection.",
  "Geek Out of Luck: camina de noche 50 millas de carretera por el desierto, en Android. Sin anuncios, sin compras, sin recopilación de datos.",
  "Geek Out of Luck : marche 50 miles de nuit sur une route du désert, sur Android. Sans publicité, sans achats, sans collecte de données.",
  "Geek Out of Luck: cammina di notte per 50 miglia su una strada nel deserto, su Android. Senza pubblicità, senza acquisti, senza raccolta di dati.",
  "Geek Out of Luck: przejdź nocą 50 mil drogi przez pustynię, na Androidzie. Bez reklam, bez zakupów, bez zbierania danych.",
  "Geek Out of Luck: пройди ночью 50 миль по дороге в пустыне на Android. Без рекламы, покупок и сбора данных."),
 ("A geek's electric car runs flat on an empty desert highway. The town is 50 miles away, and the nights are not empty.",
  "El coche eléctrico de un geek se queda sin batería en una carretera desierta. El pueblo está a 50 millas, y las noches no están vacías.",
  "La voiture électrique d'un geek tombe à plat sur une route déserte. La ville est à 50 miles, et les nuits ne sont pas vides.",
  "L'auto elettrica di un geek si scarica su una strada deserta. La città è a 50 miglia, e le notti non sono vuote.",
  "Elektryczne auto pewnego geeka rozładowuje się na pustej drodze przez pustynię. Do miasta jest 50 mil, a noce nie są puste.",
  "Электромобиль одного гика разрядился на пустом шоссе в пустыне. До города 50 миль, а ночью здесь кто-то есть."),
 ("Slide a thumb to steer. Push it up and hold it to sprint while your stamina lasts. Tap to hop.",
  "Desliza el pulgar para girar. Súbelo y mantén para esprintar mientras te quede resistencia. Toca para saltar.",
  "Glisse le pouce pour te diriger. Pousse-le vers le haut et maintiens pour sprinter tant que tu as de l'endurance. Touche pour sauter.",
  "Scorri il pollice per girare. Spingilo in su e tieni per scattare finché hai resistenza. Tocca per saltare.",
  "Przesuwaj kciuk, by skręcać. Przesuń go w górę i trzymaj, by sprintować, póki starczy sił. Dotknij, by podskoczyć.",
  "Веди пальцем, чтобы рулить. Сдвинь его вверх и держи, чтобы ускориться, пока хватает выносливости. Нажми, чтобы подпрыгнуть."),
 ("Walk twenty nights, from noon to a stop that promises help, until the town at mile 50. By day the road is only long. At dusk, eyes appear beside the road.",
  "Camina veinte noches, desde el mediodía hasta una parada que promete ayuda, hasta el pueblo en la milla 50. De día, el camino solo es largo. Al anochecer, aparecen ojos junto a la carretera.",
  "Marche vingt nuits, de midi jusqu'à un arrêt qui promet de l'aide, jusqu'à la ville au mile 50. Le jour, la route est seulement longue. Au crépuscule, des yeux apparaissent sur le bas-côté.",
  "Cammina per venti notti, da mezzogiorno a una tappa che promette aiuto, fino alla città al miglio 50. Di giorno la strada è solo lunga. Al tramonto compaiono occhi sul ciglio.",
  "Idź przez dwadzieścia nocy, każdego dnia od południa do miejsca, które obiecuje pomoc, aż do miasta na 50. mili. Za dnia droga jest tylko długa. O zmierzchu na poboczu pojawiają się oczy.",
  "Иди двадцать ночей, каждый раз от полудня до остановки, которая обещает помощь, до города на 50-й миле. Днём дорога просто длинная. В сумерках у дороги появляются глаза."),
 ("Coyotes, wolves and aliens each move in their own way. An air horn, road flares and a flashlight help against them.",
  "Los coyotes, los lobos y los alienígenas se mueven cada uno a su manera. Una bocina de aire, las bengalas y una linterna ayudan contra ellos.",
  "Les coyotes, les loups et les extraterrestres se déplacent chacun à leur manière. Une corne de brume, des fusées éclairantes et une lampe torche aident à les repousser.",
  "Coyote, lupi e alieni si muovono ognuno a modo suo. Una tromba ad aria, le fiaccole e una torcia aiutano contro di loro.",
  "Kojoty, wilki i kosmici poruszają się każdy na swój sposób. Pomagają na nich trąbka, race i latarka.",
  "Койоты, волки и пришельцы двигаются каждый по-своему. Против них помогают гудок, файеры и фонарик."),
 ("Take the car's power station along, or leave it behind. It is heavy, but its charge runs a lamp and a few useful tricks.",
  "Llévate la estación de energía del coche o déjala atrás. Pesa mucho, pero su carga alimenta una lámpara y unos cuantos trucos útiles.",
  "Emporte la station d'énergie de la voiture, ou laisse-la derrière toi. Elle est lourde, mais sa charge alimente une lampe et quelques astuces utiles.",
  "Porta con te la power station dell'auto, o lasciala lì. Pesa, ma la sua carica alimenta una lampada e qualche trucco utile.",
  "Weź ze sobą stację zasilania z auta albo ją zostaw. Jest ciężka, ale zasila lampę i kilka przydatnych sztuczek.",
  "Возьми с собой электростанцию из машины или оставь её. Она тяжёлая, но её заряда хватает на лампу и несколько полезных трюков."),
 ("Play with headphones: every sound has a place around you in 3D.", "Juega con auriculares: cada sonido tiene su lugar a tu alrededor en 3D.", "Joue avec un casque : chaque son a sa place autour de toi en 3D.", "Gioca con le cuffie: ogni suono ha il suo posto intorno a te in 3D.", "Graj w słuchawkach: każdy dźwięk ma swoje miejsce wokół ciebie w 3D.", "Играй в наушниках: у каждого звука своё место вокруг тебя в 3D."),
 ("For Android 8.0 and newer, phones and tablets.", "Para Android 8.0 y posteriores, teléfonos y tabletas.", "Pour Android 8.0 et versions ultérieures, téléphones et tablettes.", "Per Android 8.0 e versioni successive, telefoni e tablet.", "Na Androida 8.0 i nowszego, telefony i tablety.", "Для Android 8.0 и новее, телефоны и планшеты."),
 ('3D sound uses head-related impulse responses of a Neumann KU100 from the SADIE II database, Copyright 2018 University of York, under the <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a>.',
  'El sonido 3D usa respuestas al impulso relativas a la cabeza (HRIR) de un Neumann KU100, de la base de datos SADIE II, Copyright 2018 University of York, con licencia <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a>.',
  'Le son 3D utilise des réponses impulsionnelles relatives à la tête (HRIR) d\'un Neumann KU100, de la base de données SADIE II, Copyright 2018 University of York, sous licence <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a>.',
  'L\'audio 3D usa risposte all\'impulso relative alla testa (HRIR) di un Neumann KU100, dal database SADIE II, Copyright 2018 University of York, con licenza <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a>.',
  'Dźwięk 3D korzysta z odpowiedzi impulsowych głowy (HRIR) manekina Neumann KU100 z bazy SADIE II, Copyright 2018 University of York, na licencji <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a>.',
  '3D-звук использует импульсные характеристики слуха (HRIR) манекена Neumann KU100 из базы данных SADIE II, Copyright 2018 University of York, по лицензии <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a>.'),
 # The privacy policies; @ is the game's name.
 ("@: privacy policy", "@: política de privacidad", "@ : politique de confidentialité", "@: informativa sulla privacy", "@: polityka prywatności", "@: политика конфиденциальности"),
 ("Privacy policy of @ for Android.", "Política de privacidad de @ para Android.", "Politique de confidentialité de @ pour Android.", "Informativa sulla privacy di @ per Android.", "Polityka prywatności gry @ na Androida.", "Политика конфиденциальности игры @ для Android."),
 ("Effective 24 December 2026 (now also names the saved language choice; nothing else changed)",
  "En vigor desde el 24 de diciembre de 2026 (ahora también menciona el idioma elegido que se guarda; no ha cambiado nada más)",
  "En vigueur depuis le 24 décembre 2026 (mentionne désormais aussi le choix de langue enregistré ; rien d'autre n'a changé)",
  "In vigore dal 24 dicembre 2026 (ora cita anche la lingua scelta che viene salvata; non è cambiato altro)",
  "Obowiązuje od 24 grudnia 2026 r. (teraz wymienia też zapisany wybór języka; nic innego się nie zmieniło)",
  "Действует с 24 декабря 2026 г. (теперь упомянут и сохранённый выбор языка; больше ничего не изменилось)"),
 ("Effective 25 December 2026 (now also names the date of the best score; nothing else changed)",
  "En vigor desde el 25 de diciembre de 2026 (ahora también menciona la fecha de la mejor puntuación; no ha cambiado nada más)",
  "En vigueur depuis le 25 décembre 2026 (mentionne désormais aussi la date du meilleur score ; rien d'autre n'a changé)",
  "In vigore dal 25 dicembre 2026 (ora cita anche la data del punteggio migliore; non è cambiato altro)",
  "Obowiązuje od 25 grudnia 2026 r. (teraz wymienia też datę najlepszego wyniku; nic innego się nie zmieniło)",
  "Действует с 25 декабря 2026 г. (теперь упомянута и дата лучшего счёта; больше ничего не изменилось)"),
 ("Data we collect", "Datos que recopilamos", "Données que nous collectons", "Dati che raccogliamo", "Jakie dane zbieramy", "Какие данные мы собираем"),
 ("None. @ does not collect, store on any server, share or sell personal data or any other data about you or your device.",
  "Ninguno. @ no recopila, no guarda en ningún servidor, no comparte ni vende datos personales ni ningún otro dato sobre ti o tu dispositivo.",
  "Aucune. @ ne collecte pas, n'enregistre sur aucun serveur, ne partage pas et ne vend pas de données personnelles ni aucune autre donnée sur toi ou ton appareil.",
  "Nessuno. @ non raccoglie, non salva su alcun server, non condivide e non vende dati personali né altri dati su di te o sul tuo dispositivo.",
  "Żadnych. @ nie zbiera, nie przechowuje na żadnym serwerze, nie udostępnia ani nie sprzedaje danych osobowych ani żadnych innych danych o tobie lub twoim urządzeniu.",
  "Никакие. @ не собирает, не хранит на серверах, не передаёт и не продаёт персональные данные или любые другие данные о тебе или твоём устройстве."),
 ("What the app does on your device", "Qué hace la aplicación en tu dispositivo", "Ce que fait l'application sur ton appareil", "Cosa fa l'app sul tuo dispositivo", "Co aplikacja robi na twoim urządzeniu", "Что приложение делает на твоём устройстве"),
 ("The app asks for no permissions and does not connect to the internet.", "La aplicación no pide permisos y no se conecta a internet.", "L'application ne demande aucune autorisation et ne se connecte pas à internet.", "L'app non chiede autorizzazioni e non si connette a internet.", "Aplikacja nie prosi o żadne uprawnienia i nie łączy się z internetem.", "Приложение не запрашивает разрешений и не подключается к интернету."),
 ("The app contains no ads, no analytics and no third-party SDKs.", "La aplicación no contiene anuncios, herramientas de análisis ni SDK de terceros.", "L'application ne contient ni publicité, ni outil d'analyse, ni SDK tiers.", "L'app non contiene pubblicità, strumenti di analisi né SDK di terze parti.", "Aplikacja nie zawiera reklam, narzędzi analitycznych ani zewnętrznych SDK.", "В приложении нет рекламы, аналитики и сторонних SDK."),
 ("The app collects no data from anyone, children included.", "La aplicación no recopila datos de nadie, tampoco de los niños.", "L'application ne collecte les données de personne, enfants compris.", "L'app non raccoglie dati di nessuno, bambini compresi.", "Aplikacja nie zbiera danych od nikogo, także od dzieci.", "Приложение не собирает ничьих данных, в том числе данных детей."),
 ("Children", "Niños", "Enfants", "Bambini", "Dzieci", "Дети"),
 ("Changes", "Cambios", "Modifications", "Modifiche", "Zmiany", "Изменения"),
 ("If this policy changes, the new version appears on this page with a new effective date.", "Si esta política cambia, la nueva versión aparecerá en esta página con una nueva fecha de entrada en vigor.", "Si cette politique change, la nouvelle version paraîtra sur cette page avec une nouvelle date d'entrée en vigueur.", "Se questa informativa cambia, la nuova versione apparirà in questa pagina con una nuova data di entrata in vigore.", "Jeśli ta polityka się zmieni, nowa wersja pojawi się na tej stronie z nową datą obowiązywania.", "Если эта политика изменится, новая версия появится на этой странице с новой датой вступления в силу."),
 ("Contact", "Contacto", "Contact", "Contatti", "Kontakt", "Контакты"),
 ('Email <a href="mailto:games@mysiak.dev">games@mysiak.dev</a>, or write to the address above.',
  'Escribe a <a href="mailto:games@mysiak.dev">games@mysiak.dev</a> o a la dirección postal de arriba.',
  'Écris à <a href="mailto:games@mysiak.dev">games@mysiak.dev</a> ou à l\'adresse postale ci-dessus.',
  'Scrivi a <a href="mailto:games@mysiak.dev">games@mysiak.dev</a> o all\'indirizzo postale qui sopra.',
  'Napisz na <a href="mailto:games@mysiak.dev">games@mysiak.dev</a> albo na adres podany powyżej.',
  'Пиши на <a href="mailto:games@mysiak.dev">games@mysiak.dev</a> или на почтовый адрес, указанный выше.'),
]
ADDR = "ul. Generała Włodzimierza Potasińskiego 2/34, 32-005 Niepołomice, "
LAND = ("Poland", "Polonia", "Pologne", "Polonia", "Polska", "Польша")
KEPT = [" This data never leaves the device. Android backup is off for the app, so the data is not copied to a cloud backup. When you uninstall the app, Android deletes this data.",
  " Estos datos nunca salen del dispositivo. La copia de seguridad de Android está desactivada para la aplicación, así que los datos no se copian a la nube. Cuando desinstalas la aplicación, Android borra estos datos.",
  " Ces données ne quittent jamais l'appareil. La sauvegarde Android est désactivée pour l'application : les données ne sont donc pas copiées dans le cloud. Quand tu désinstalles l'application, Android supprime ces données.",
  " Questi dati non lasciano mai il dispositivo. Il backup di Android è disattivato per l'app, quindi i dati non vengono copiati nel cloud. Quando disinstalli l'app, Android elimina questi dati.",
  " Te dane nigdy nie opuszczają urządzenia. Kopia zapasowa Androida jest dla aplikacji wyłączona, więc dane nie trafiają do chmury. Gdy odinstalujesz aplikację, Android usuwa te dane.",
  " Эти данные никогда не покидают устройство. Резервное копирование Android для приложения отключено, поэтому данные не копируются в облако. При удалении приложения Android удаляет и эти данные."]
def saves(*rows):
    T.append(tuple(r + k for r, k in zip(rows, KEPT)))
saves("The app saves your best score and its date, the total distance you ran and the language you pick in its private storage on your device, only to use them in the game.",
  "La aplicación guarda tu mejor puntuación y su fecha, la distancia total recorrida y el idioma que eliges en su almacenamiento privado en tu dispositivo, solo para usarlos en el juego.",
  "L'application enregistre ton meilleur score et sa date, la distance totale parcourue et la langue que tu choisis dans son stockage privé sur ton appareil, uniquement pour s'en servir dans le jeu.",
  "L'app salva il tuo punteggio migliore e la sua data, la distanza totale percorsa e la lingua che scegli nella sua memoria privata sul tuo dispositivo, solo per usarli nel gioco.",
  "Aplikacja zapisuje twój najlepszy wynik i jego datę, łączny przebiegnięty dystans i wybrany język w swojej prywatnej pamięci na twoim urządzeniu, wyłącznie na potrzeby gry.",
  "Приложение сохраняет твой лучший счёт и его дату, общую пройденную дистанцию и выбранный язык в своём закрытом хранилище на твоём устройстве, только для использования в игре.")
saves("The app saves your best result, your progress and the language you pick in its private storage on your device, only to use them in the game.",
  "La aplicación guarda tu mejor resultado, tu progreso y el idioma que eliges en su almacenamiento privado en tu dispositivo, solo para usarlos en el juego.",
  "L'application enregistre ton meilleur résultat, ta progression et la langue que tu choisis dans son stockage privé sur ton appareil, uniquement pour s'en servir dans le jeu.",
  "L'app salva il tuo risultato migliore, i tuoi progressi e la lingua che scegli nella sua memoria privata sul tuo dispositivo, solo per usarli nel gioco.",
  "Aplikacja zapisuje twój najlepszy wynik, twoje postępy i wybrany język w swojej prywatnej pamięci na twoim urządzeniu, wyłącznie na potrzeby gry.",
  "Приложение сохраняет твой лучший результат, твой прогресс и выбранный язык в своём закрытом хранилище на твоём устройстве, только для использования в игре.")
by = ("{} is published by Mateusz Mysiak, ", "{} es una publicación de Mateusz Mysiak, ", "{} est publié par Mateusz Mysiak, ", "{} è pubblicato da Mateusz Mysiak, ", "Wydawcą gry {} jest Mateusz Mysiak, ", "Издатель игры {}: Mateusz Mysiak, ")
was = ("(formerly Dune Dash)", "(antes Dune Dash)", "(anciennement Dune Dash)", "(in precedenza Dune Dash)", "(dawniej Dune Dash)", "(ранее Dune Dash)")
for names in ([f"Gridlock Courier {w}" for w in was], ["Geek Out of Luck"] * 6):
    T.append(tuple(b.format(n) + ADDR + l + " (NIP 7142023440)." for b, n, l in zip(by, names, LAND)))
mail = '<a href="mailto:games@mysiak.dev">games@mysiak.dev</a>'
T.append(tuple(f"{a}: {ADDR}{l}<br>{n}: 7142023440 · {v}: PL7142023440 · REGON: 061682408 · D-U-N-S: 427366416<br>{e}: {mail}" for a, l, n, v, e in zip(
    ("Address", "Dirección", "Adresse", "Indirizzo", "Adres", "Адрес"), LAND,
    ("NIP (tax ID)", "NIP (identificación fiscal)", "NIP (numéro fiscal)", "NIP (codice fiscale)", "NIP", "NIP (налоговый номер)"),
    ("EU VAT", "IVA UE", "TVA UE", "IVA UE", "VAT UE", "НДС ЕС"), ("Email", "Correo", "E-mail", "Email", "E-mail", "Эл. почта"))))
T.append(tuple(f"Mateusz Mysiak, {ADDR}{l} · NIP 7142023440 · D-U-N-S 427366416 · {mail}" for l in LAND))
# Image descriptions.
T += [
 ("Gridlock Courier: the courier runs along the roofs of parked trucks on a jammed desert highway",
  "Gridlock Courier: el mensajero corre por los techos de los camiones parados en una autopista atascada del desierto",
  "Gridlock Courier : le coursier court sur le toit des camions à l'arrêt sur une autoroute du désert bloquée",
  "Gridlock Courier: il corriere corre sui tetti dei camion fermi su un'autostrada bloccata nel deserto",
  "Gridlock Courier: kurier biegnie po dachach ciężarówek na zakorkowanej pustynnej autostradzie",
  "Gridlock Courier: курьер бежит по крышам фур на шоссе в пустыне, стоящем в пробке"),
 ("Geek Out of Luck title screen on an empty desert road", "Pantalla de inicio de Geek Out of Luck en una carretera desierta", "Écran d'accueil de Geek Out of Luck sur une route déserte", "Schermata iniziale di Geek Out of Luck su una strada deserta", "Ekran startowy Geek Out of Luck na pustej pustynnej drodze", "Начальный экран Geek Out of Luck на пустой дороге в пустыне"),
 ("Geek Out of Luck title screen on the desert road", "Pantalla de inicio de Geek Out of Luck en la carretera del desierto", "Écran d'accueil de Geek Out of Luck sur la route du désert", "Schermata iniziale di Geek Out of Luck sulla strada nel deserto", "Ekran startowy Geek Out of Luck na pustynnej drodze", "Начальный экран Geek Out of Luck на дороге в пустыне"),
 ("The geek stands next to his flat electric car", "El geek junto a su coche eléctrico sin batería", "Le geek à côté de sa voiture électrique à plat", "Il geek accanto alla sua auto elettrica scarica", "Geek stoi obok swojego rozładowanego elektrycznego auta", "Гик стоит рядом со своим разряженным электромобилем"),
 ("Gridlock Courier start screen with the rank and the moves", "Pantalla de inicio de Gridlock Courier con el rango y los movimientos", "Écran d'accueil de Gridlock Courier avec le rang et les mouvements", "Schermata iniziale di Gridlock Courier con il grado e le mosse", "Ekran startowy Gridlock Courier z rangą i ruchami", "Начальный экран Gridlock Courier с рангом и приёмами"),
 ("The courier runs along the roofs of parked trucks", "El mensajero corre por los techos de los camiones parados", "Le coursier court sur le toit des camions à l'arrêt", "Il corriere corre sui tetti dei camion fermi", "Kurier biegnie po dachach stojących ciężarówek", "Курьер бежит по крышам стоящих фур"),
]
TABLE = {}
for row in T:
    assert len(row) == 6 and all(row), row[0]
    for game in ("Gridlock Courier", "Geek Out of Luck") if "@" in row[0].replace("games@", "") else ("",):
        r = [c.replace("games@", "\0").replace("@", game).replace("\0", "games@") if game else c for c in row]
        TABLE[r[0]] = r
used = set()


def chrome(html, page, lang):
    """The language links and the hreflang tags, new each time."""
    html = re.sub(r'<nav class="langs">.*?</nav>', "", html)
    html = re.sub(r'<link rel="(?:alternate|canonical)"[^>]*>\n', "", html)
    url = page.removesuffix("index.html")
    path = lambda l: ("" if l == "en" else l + "/") + url
    up = "../" * (page.count("/") + (lang != "en"))
    heads = f'<link rel="canonical" href="{SITE}{path(lang)}">\n'
    heads += "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{path(l)}">\n' for l in LANGS)
    heads += f'<link rel="alternate" hreflang="x-default" href="{SITE}{url}">\n'
    links = "".join(f'<span aria-current="true">{n}</span>' if l == lang else f'<a href="{(up + path(l)) or "./"}" lang="{l}" hreflang="{l}">{n}</a>' for l, n in LANGS.items())
    html = html.replace("</head>", heads + "</head>")
    return html.replace("</div></header>", f'<nav class="langs">{links}</nav></div></header>')


def tr(en, i, where):
    if en in SAME or not en:
        return en
    assert en in TABLE, f"{where}: no translation of {en!r}"
    used.add(en)
    return TABLE[en][i]


for page in PAGES:
    src = chrome((ROOT / page).read_text(), page, "en")
    (ROOT / page).write_text(src)
    for i, lang in enumerate(LANGS):
        if lang == "en":
            continue
        t = lambda s: tr(s, i, page)
        s = src.replace('<html lang="en">', f'<html lang="{lang}">')
        s = re.sub(r'(<nav class="langs">.*?</nav>)', "", s)
        s = re.sub(r"<title>(.*?)</title>", lambda m: f"<title>{t(m[1])}</title>", s)
        s = re.sub(r'(name="description" content=")(.*?)"', lambda m: m[1] + t(m[2]) + '"', s)
        s = re.sub(r'alt="(.*?)"', lambda m: f'alt="{t(m[1])}"', s)
        s = re.sub(r'(<a class="(?:home|play)"[^>]*>)(.*?)</a>', lambda m: m[1] + t(m[2]) + "</a>", s)
        s = re.sub(r"(<(h1|h2|h3|li)(?: id=\"[a-z]+\")?>)(?!<a )(.*?)</\2>", lambda m: m[1] + t(m[3]) + f"</{m[2]}>", s)
        s = re.sub(r"(<p[^>]*>)(?!<a class=\"play\")(.*?)</p>", lambda m: m[1] + t(m[2]) + "</p>", s)
        s = re.sub(r"(<footer><div>)(.*?)</div>", lambda m: m[1] + t(m[2]) + "</div>", s)
        s = re.sub(r"(details\?id=[a-z.]+)", rf"\1&amp;hl={lang}", s)
        s = s.replace("../style.css", "style.css").replace("./style.css", "style.css")
        up = "../" * (page.count("/") + 1)
        s = s.replace('href="style.css"', f'href="{up}style.css"')
        s = re.sub(r'src="(?:\.\./)?img/([^"]+)"', lambda m: f'src="{up}img/{lang + "/" if m[1] in OWN_IMAGES else ""}{m[1]}"', s)
        s = chrome(s, page, lang)
        out = ROOT / lang / page
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(s)
for k in TABLE.keys() - used:
    print("not used:", k[:70])
