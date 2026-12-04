#!/usr/bin/env python3
"""Editorial corrections, preserving test scope and localized facts."""
import json,re,html,sys
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import localize as L
def read(p):return p.read_text('utf-8')
def write(p,s):p.write_text(s,encoding='utf-8')
P={}
for p in (R/'site-source').rglob('*.html'):
    slug=p.stem
    P[slug]=[p,read(p),{l:json.loads(read(R/'locales'/l/(slug+'.json'))) for l in ('de','ru')}]
def edit(slug,old,en,de,ru):
    p,s,ds=P[slug]
    keys=L.units(s)
    if old not in keys:raise ValueError(f'{slug}: missing {old[:100]}')
    if old!=en:
        variants=[html.escape(old,quote=False),html.escape(old,quote=True),old]
        for v in dict.fromkeys(variants):
            if v in s:
                s=s.replace(v,html.escape(en,quote=False) if v!=html.escape(old,quote=True) or '"' not in en else html.escape(en,quote=True))
        # Mirrors contain the same public English passages where applicable.
        for md in [R/'README.md',*R.glob('projects/*.md'),*R.glob('inventory/*.md'),*R.glob('notes/*.md')]:
            c=read(md)
            if old in c:write(md,c.replace(old,en))
    for l,v in [('de',de),('ru',ru)]:
        m=ds[l]['translations'];m.pop(old,None);m[en]=v
    P[slug][1]=s
def select(slug,needle,en,de,ru):
    keys=[k for k in L.units(P[slug][1]) if needle in k]
    if len(keys)!=1:raise ValueError(f'{slug}: {needle}: {len(keys)}')
    edit(slug,keys[0],en,de,ru)
def add(slug,en,de,ru):
    for l,v in [('de',de),('ru',ru)]:P[slug][2][l]['translations'][en]=v
# Metadata: use actual count in all languages, including social preview.
edit('notes','Forty-three troubleshooting cases from OPNsense, IPv6, Windows identity, switching, NAS and Proxmox.',
     '47 troubleshooting cases from OPNsense, IPv6, Windows identity, switching, NAS and Proxmox.',
     '47 dokumentierte Fehlerfälle rund um OPNsense, IPv6, Windows, Netzwerktechnik, NAS und Proxmox.',
     '47 случаев диагностики OPNsense, IPv6, Windows, сетевого оборудования, NAS и Proxmox.')
# Use an unbroken sentence across all languages rather than forcing punctuation across an emphasis boundary.
p,s,ds=P['barox-config-tool']
old='That count is <em>not</em> a claim that 6,644 commands were executed successfully on a physical switch.'
assert old in s
P['barox-config-tool'][1]=s.replace(old,'That figure does not mean that 6,644 commands were successfully executed on a physical switch.')
# The first text unit includes preceding sentences. Preserve them in each language.
for l in ('de','ru'):
    m=ds[l]['translations']
    k=next(k for k in m if k.endswith('That count is'))
    k2=next(k for k in m if k.startswith('a claim that 6,644 commands'))
    v=m.pop(k)
    m.pop(k2)
    if l=='de':
        assert 'Diese Zahl bedeutet' in v
        v=v.split('Diese Zahl bedeutet')[0]+'Die Zahl bedeutet nicht, dass 6.644 Befehle erfolgreich auf einem physischen Switch ausgeführt wurden.'
    else:
        # Keep the preceding translated context, replace only the final fragment.
        v=re.sub(r'(?:Это|Эта цифра|Это число|Эта сумма|Эта величина)[^.]*$','',v).rstrip()
        v=v+' Это не означает, что 6 644 команды были успешно выполнены на физическом коммутаторе.'
    new=k.removesuffix('That count is')+'That figure does not mean that 6,644 commands were successfully executed on a physical switch.'
    m[new]=v
# PKI semantics: pathLenConstraint excludes further non-self-issued intermediate CAs.
select('zenarmor','a zero path-length limit',
'On 27 November I gained access to the advanced Zenarmor features and tried full TLS inspection on two selected websites, not on all traffic. I issued a dedicated subordinate inspection CA from my existing Windows AD CS enterprise root. The root private key remained on the CA server. The subordinate certificate had CA constraints, a path length constraint of zero (no further non-self-issued intermediate CAs beneath it), and the Server Authentication extended key usage. Its chain and revocation checks passed on Windows.',
'Am 27. November erhielt ich Zugang zu den erweiterten Zenarmor-Funktionen und testete die vollständige TLS-Inspektion für zwei ausgewählte Websites, nicht für den gesamten Datenverkehr. Meine bestehende Enterprise-Root-CA unter Windows AD CS stellte dafür ein Zertifikat für eine untergeordnete Zertifizierungsstelle aus. Der private Schlüssel der Root-CA blieb auf dem CA-Server. Das Zertifikat enthielt die CA-Eigenschaft, eine Pfadlängenbeschränkung von null (keine weiteren nicht selbst ausgestellten Zwischen-CAs darunter) und die erweiterte Schlüsselverwendung Server Authentication. Zertifikatskette und Widerrufsprüfung waren unter Windows erfolgreich.',
'27 ноября я получил доступ к расширенным функциям Zenarmor и испытал полную TLS-инспекцию на двух выбранных сайтах, а не на всём трафике. Мой существующий корпоративный корневой центр сертификации Windows AD CS выдал сертификат отдельному подчинённому центру для TLS-инспекции. Закрытый ключ корневого центра остался на сервере CA. В сертификате были признак CA, ограничение длины пути, равное нулю (ниже него не допускаются дополнительные промежуточные центры, кроме самовыданных сертификатов), и расширенное назначение ключа Server Authentication. Проверки цепочки и отзыва в Windows прошли успешно.')
# State the scope of the routing benchmark; no assumptions about other IPS engines.
old='Routing tests reached 9.34 Gbit/s on IPv4 and 9.25 Gbit/s on IPv6 with the inspection engine off. I investigated queue drops, receive misses and the limits of traffic inspection.'
for slug in ('index','work-index'):
    edit(slug,old,'Routing tests reached 9.34 Gbit/s on IPv4 and 9.25 Gbit/s on IPv6 with the Zenarmor engine stopped. I investigated queue drops, receive misses and the limits of traffic inspection.',
    'Bei Routingtests mit gestoppter Zenarmor-Engine erreichte ich 9,34 Gbit/s unter IPv4 und 9,25 Gbit/s unter IPv6. Ich untersuchte verworfene Pakete in Warteschlangen, Receive Misses und die Grenzen der Verkehrsinspektion.',
    'В тестах маршрутизации с остановленным движком Zenarmor я получил 9,34 Гбит/с по IPv4 и 9,25 Гбит/с по IPv6. Исследовал потери в очередях, пропуски пакетов при приёме (RX Misses) и пределы производительности инспекции трафика.')
edit('network-performance','Routing, inspection engine off','Routing, Zenarmor engine stopped','Routing bei gestoppter Zenarmor-Engine','Маршрутизация с остановленным Zenarmor')
select('network-performance','Enabling IEEE 802.3x Flow Control',
'After enabling IEEE 802.3x Flow Control specifically on the gateway-to-switch link, I recorded no further receive misses or queue drops in repeat runs of 300 and 900 seconds, and no worker restart. I did not enable pause-frame handling globally. The result supports that link-specific change for the tested workload; it does not resolve the inspection-worker stalls.',
'Nachdem ich IEEE 802.3x Flow Control gezielt auf der Verbindung zwischen Gateway und Switch aktiviert hatte, traten bei Wiederholungstests über 300 und 900 Sekunden weder weitere Receive Misses noch verworfene Pakete in den Warteschlangen auf. Der Worker wurde nicht neu gestartet. Pause-Frames habe ich nicht im gesamten Netz aktiviert. Das bestätigt den Nutzen der Änderung für die geprüfte Last, erklärt jedoch nicht die Stillstände des Zenarmor-Workers.',
'После включения IEEE 802.3x Flow Control только на соединении шлюза с коммутатором в повторных тестах длительностью 300 и 900 секунд не было новых RX Misses, потерь в очередях или перезапусков рабочего процесса. Во всей сети Flow Control я не включал. Результат подтверждает пользу изменения при проверенной нагрузке, но не объясняет зависания рабочего процесса Zenarmor.')
select('bixssenger','zero final video RTP loss',
'The FluffyGate push gateway uses Firebase Cloud Messaging with event identifiers rather than plaintext message bodies. I checked background notifications on a phone and tested voice and video calls. A browser Wi-Fi session delivered portrait HD video at 720 × 1280, averaging 27.8 frames per second; the final video RTP loss counter was zero in that run.',
'Das Push-Gateway FluffyGate nutzt Firebase Cloud Messaging mit Ereigniskennungen statt unverschlüsselter Nachrichteninhalte. Ich habe Benachrichtigungen im Hintergrund auf einem Smartphone sowie Sprach- und Videoanrufe getestet. In einer WLAN-Sitzung im Browser wurde HD-Video im Hochformat mit 720 × 1280 und durchschnittlich 27,8 Bildern pro Sekunde übertragen; der Zähler für verlorene Video-RTP-Pakete stand am Ende dieses Tests auf null.',
'Шлюз push-уведомлений FluffyGate использует Firebase Cloud Messaging и передаёт идентификаторы событий, а не открытый текст сообщений. Я проверил фоновые уведомления на телефоне, голосовые и видеозвонки. В браузерном тесте по Wi-Fi видео в портретном HD-разрешении 720 × 1280 передавалось в среднем с частотой 27,8 кадра в секунду; итоговый счётчик потерь видеопакетов RTP был равен нулю.')
# Keep dated checkpoint, distinguish it from the newer version registry.
select('proxmox-v1.7','Updated 26 November 2026:',
'At the 26 November 2026 checkpoint, the 18-VM lab ran Proxmox VE 9.3.1 on Debian 13.8. I checked the host reboot, storage, KDE/MikroTik client path and Taranac maintenance. The IPv6-only WAN and DHCPv6-PD test of the independent OPNsense clone remains open. The older chapters record their own dated observations, and this index keeps its original URL.',
'Beim dokumentierten Stand vom 26. November 2026 lief das Labor mit 18 VMs unter Proxmox VE 9.3.1 auf Debian 13.8. Ich prüfte den Neustart des Hosts, den Speicher, die Verbindung zwischen KDE und MikroTik sowie die Taranac-Wartung. Der WAN-Test mit reinem IPv6 und DHCPv6-PD am unabhängigen OPNsense-Klon steht noch aus. Die älteren Kapitel behalten ihre Datumsangaben; die URL dieses Index bleibt unverändert.',
'По состоянию на 26 ноября 2026 года лаборатория из 18 виртуальных машин работала на Proxmox VE 9.3.1 и Debian 13.8. Я проверил перезагрузку хоста, хранилище, соединение KDE с MikroTik и обслуживание Taranac. Испытание WAN только с IPv6 и DHCPv6-PD независимого клона OPNsense ещё предстоит. В ранних главах сохранены даты наблюдений; адрес указателя не меняется.')
select('proxmox-v1.7','The lab still contains 18 VMs',
'Updated 4 December 2026: the lab still contains 18 VMs and 12 distinct router/firewall platforms. The current version register records RouterOS 7.25.2, pfSense CE 2.9.2, SFOS 23.0 GA, VyOS 2026.11 Scutum, virtual OPNsense 26.7.10_3, OpenFW 4.6.0 and OpenWISP 26.09.5. Some versions were confirmed by me as the operator rather than by a fresh functional test.',
'Aktualisiert am 4. Dezember 2026: Das Labor umfasst weiterhin 18 VMs und 12 verschiedene Router-/Firewall-Plattformen. Das aktuelle Versionsverzeichnis enthält RouterOS 7.25.2, pfSense CE 2.9.2, SFOS 23.0 GA, VyOS 2026.11 Scutum, die virtuelle OPNsense 26.7.10_3, OpenFW 4.6.0 und OpenWISP 26.09.5. Einige Versionsstände habe ich als Betreiber bestätigt, ohne einen neuen Funktionstest durchzuführen.',
'Обновлено 4 декабря 2026 года: в лаборатории по-прежнему 18 виртуальных машин и 12 различных платформ маршрутизаторов и межсетевых экранов. В актуальном перечне версий указаны RouterOS 7.25.2, pfSense CE 2.9.2, SFOS 23.0 GA, VyOS 2026.11 Scutum, виртуальная OPNsense 26.7.10_3, OpenFW 4.6.0 и OpenWISP 26.09.5. Некоторые версии я подтвердил как оператор, не проводя новых функциональных испытаний.')
# Do not infer the form of study from English "part-time".
k=next(k for k in P['about'][2]['de']['translations'] if "Alongside my master's program" in k)
edit('about',k,"Alongside my master's program, I also studied in a correspondence program at the Faculty of Informatics and Computer Engineering (FIOT) at Kyiv Polytechnic Institute, specializing in Computer Systems and Networks.",
'Parallel zum Masterstudium studierte ich im Fernstudium an der Fakultät für Informatik und Computertechnik (FIOT) des Polytechnischen Instituts Kyjiw mit dem Schwerpunkt Computersysteme und Netzwerke.',
'Параллельно с магистратурой я учился заочно на факультете информатики и вычислительной техники (ФИВТ) Киевского политехнического института по направлению «Компьютерные системы и сети».')
# The public portfolio distinguishes personal projects from professional employment.
en='Cloud services and Android development';de='Cloud-Dienste und Android-Entwicklung';ru='Облачные сервисы и разработка под Android'
en2='Private VPS operations, Docker, Caddy, Matrix Synapse, PostgreSQL, Flutter client adaptation, signed Android releases and encrypted backup recovery.'
de2='Betrieb eines privaten VPS, Docker, Caddy, Matrix Synapse, PostgreSQL, Anpassung eines Flutter-Clients, signierte Android-Versionen und Wiederherstellung aus verschlüsselten Sicherungen.'
ru2='Эксплуатация частного VPS, Docker, Caddy, Matrix Synapse, PostgreSQL, адаптация клиента Flutter, подписанные релизы Android и восстановление из зашифрованных резервных копий.'
p,s,ds=P['about'];anchor='<article class="mini-card"><h3>Monitoring and troubleshooting</h3>'
assert anchor in s
P['about'][1]=s.replace(anchor,f'<article class="mini-card"><h3>{en}</h3><p>{en2}</p></article>\n        '+anchor,1)
add('about',en,de,ru);add('about',en2,de2,ru2)
# SVG: extend existing network overview with a separate VPS node and dashed management tunnel.
edit('index','Primary internet and LTE backup connect to OPNsense, which separates the trusted, guest and virtual test environments.',
'Primary internet and LTE backup connect to OPNsense, which separates the trusted, guest and virtual test environments. A separate WireGuard tunnel connects the messaging VPS to monitoring and backups.',
'Hauptanschluss und LTE-Reserve führen zum OPNsense-Gateway, das internes Netz, Gastnetz und virtuelle Testumgebung trennt. Ein separater WireGuard-Tunnel verbindet den Messenger-VPS mit Monitoring und Datensicherung.',
'Основной интернет и резервный LTE подключены к OPNsense, который разделяет внутреннюю сеть, гостевую сеть и виртуальную тестовую среду. Отдельный туннель WireGuard связывает VPS мессенджера с мониторингом и резервным копированием.')
edit('index','The home network and the virtual test environment have separate access policies.',
'The home network and virtual lab have separate access policies. The VPS tunnel carries monitoring and backup traffic; chat delivery is independent of it.',
'Für Heimnetz und virtuelles Labor gelten getrennte Zugriffsregeln. Über den VPS-Tunnel laufen Monitoring und Sicherungen; die Nachrichtenübermittlung ist davon unabhängig.',
'Для домашней сети и виртуальной лаборатории действуют отдельные правила доступа. Туннель к VPS используется для мониторинга и резервного копирования; доставка сообщений от него не зависит.')
p,s,ds=P['index']
# Add a full-width lower box to retain legibility at mobile widths. Route dashed line along right edge.
s=s.replace('viewBox="0 0 500 315"','viewBox="0 0 500 398"',1)
s=s.replace('</svg>','''<path d="M361 137H493V349H400" fill="none" stroke="#74d9d8" stroke-width="2" stroke-dasharray="5 6"/>
 <rect x="100" y="325" width="300" height="52" rx="10" fill="#12293d" stroke="#74d9d8"/>
 <text x="250" y="346" fill="#e2f1f9" font-size="15" font-weight="650" text-anchor="middle">Messaging VPS</text>
 <text x="250" y="364" fill="#9cc4d0" font-size="11" text-anchor="middle">WireGuard · Monitoring · Backups</text>
 </svg>''',1)
P['index'][1]=s
add('index','Messaging VPS','Messenger-VPS','VPS мессенджера')
add('index','WireGuard · Monitoring · Backups','WireGuard · Monitoring · Sicherungen','WireGuard · мониторинг · копии')
# Keep historical Suricata architecture separate from statements about current activation.
for slug in ('index','opnsense','opnsense-ipv6','hardware','zenarmor','zenarmor-multicore'):
    p,s,ds=P[slug]
    # Only the unambiguous historical routing/IPS wording needs changing.
    for k in list(ds['de']['translations']):
        if k.startswith('I use Zenarmor for application and web-category filtering'):
            edit(slug,k,'I use Zenarmor for application and web-category filtering alongside OPNsense. I have tested a controlled category block on a client. In separate Suricata IPS tests, I independently verified a controlled signature drop. The tested Suricata configuration used PF divert-to rather than Zenarmor’s Netmap interfaces.',
            'Ich nutze Zenarmor ergänzend zu OPNsense, um Anwendungen und Webkategorien zu filtern. Eine gezielte Kategoriesperre habe ich mit einem Client getestet. In getrennten Suricata-IPS-Tests bestätigte ich eine gezielte Blockierung anhand einer Signatur. Die getestete Suricata-Konfiguration nutzte PF divert-to statt der Netmap-Schnittstellen von Zenarmor.',
            'Я использую Zenarmor вместе с OPNsense для фильтрации приложений и веб-категорий. Проверил блокировку выбранной категории на клиенте. В отдельных испытаниях Suricata IPS подтвердил блокировку по сигнатуре. В проверенной конфигурации Suricata использовался PF divert-to, а не интерфейсы Netmap Zenarmor.')
        if 'Suricata remains separate on PF divert-to.' in k:
            edit(slug,k,k.replace('Suricata remains separate on PF divert-to.','At that checkpoint, Suricata used a separate PF divert-to path.'),
            ds['de']['translations'][k].replace('Suricata arbeitet weiterhin separat über PF divert-to.','Zu diesem Zeitpunkt nutzte Suricata separat PF divert-to.'),
            ds['ru']['translations'][k].replace('Suricata работает отдельно через PF divert-to.','На тот момент Suricata использовала отдельный путь PF divert-to.'))
# Curated phrase-level corrections across all dictionaries. Do not blanket-replace protocol labels.
DE={
'Zertifikatsvertrauensfehler':'Probleme mit der Zertifikatsprüfung',
'Recovery-Zugang':'Notfallzugang','Recovery-Plan':'Wiederherstellungsplan',
'Recovery-Skript':'Wiederherstellungsskript','Recovery-Notizen':'Notizen zur Wiederherstellung',
'Recovery-Schritte':'Schritte zur Wiederherstellung','Recovery-Liste':'Wiederherstellungsliste',
'Für ein Bedarfslabor ist das geeignet':'Für eine Testumgebung, die ich bei Bedarf starte, ist das geeignet',
'Inspection-Durchsatz':'Durchsatz bei aktiver Verkehrsinspektion',
'Computerzertifikatsregistrierung':'Ausstellung von Computerzertifikaten',
'funktionierenden Funktion':'funktionsfähigen Lösung',
'Sicherungsintegrität':'die Integrität der Datensicherungen',
'mit einem realen Laptop':'mit einem physisch angeschlossenen Laptop',
'mit einem realen Ethernet-Laptop':'mit einem per Ethernet angeschlossenen Laptop',
'Wettlaufsituation beim Systemstart ohne die übrigen States zu löschen abgefangen':'Wettlaufsituation beim Systemstart abgefangen, ohne die übrigen States zu löschen',
'Omada schloss TLS 1.3 ab':'Omada baute die TLS-1.3-Verbindung auf',
'Windows Server 2025-Domänencontroller':'Domänencontroller mit Windows Server 2025',
'Kennwortalterungsrichtlinie':'Richtlinie zur Kennwortgültigkeit',
'Windows-Server-Controller':'Domänencontroller',
'Verzeichniscontroller':'Domänencontroller',
'Inspection-Werkzeugen':'Werkzeugen zur Verkehrsinspektion',
'Testbuild':'Testversion',
'Die Person hinter BiXCore':'Wer hinter BiXCore steht',
}
RU={
'Синтетическая передача зашифрованных аудио и видео':'Передача зашифрованных тестовых аудио- и видеопотоков',
'Насыщение CPU и давление на память':'Предельная загрузка процессора и высокая нагрузка на память',
'на восходящем соединении шлюза':'на uplink-порту шлюза',
'на этом линке':'на этом соединении','скорость линка':'скорость соединения','Скорость линка':'Скорость соединения',
'Для лаборатории по требованию':'Для лаборатории, запускаемой по необходимости,',
'датированные наблюдения':'наблюдения с указанием даты',
'восстановления snapshot':'восстановления из снимка состояния',
'Моя виртуальная лаборатория firewall':'Моя виртуальная лаборатория межсетевых экранов',
'Как я тестирую firewall в Proxmox':'Как я тестирую межсетевые экраны в Proxmox',
'Firewall в лаборатории':'Межсетевые экраны в лаборатории',
'правил firewall':'правил межсетевого экрана',
'управляемых свитчей':'управляемых коммутаторов',
'со свитчем':'с коммутатором',
'сервисные действия ACME':'действия ACME для перезапуска служб',
'разрешение доменных учётных записей и групп':'распознавание доменных учётных записей и групп',
'реальная QR-активация':'активация по QR-коду',
'старой зашифрованной перепиской':'прежней зашифрованной перепиской',
'не завершённая степень PhD':'не полученная степень PhD',
'восстановление snapshot':'восстановление из снимка состояния',
'Негативные тесты':'Проверки блокировки запрещённого трафика',
'негативных проверок изоляции':'проверок блокировки запрещённых соединений',
'снимок списка работающих контейнеров':'снимок экрана со списком работающих контейнеров',
'VPN restart':'перезапуск VPN','Plex watchdog':'служба мониторинга Plex','NAS watchdog':'служба мониторинга на NAS',
'NetBIOS discovery broadcasts':'широковещательные запросы обнаружения NetBIOS',
'сервисов Matrix':'служб Matrix',
'после следующего logon':'после следующего входа в систему',
'проверяет hash пакета':'проверяет хеш пакета',
}
# Context-sensitive rewrites of entire translated units; the canonical technical facts stay intact.
def local(slug,lang,needle,value):
    m=P[slug][2][lang]['translations']
    keys=[k for k in m if needle in k]
    if len(keys)!=1:raise ValueError(f'{slug}/{lang} {needle}: {len(keys)}')
    m[keys[0]]=value
local('linux-mobile-identity','de','For Android, I used mobile device management',
'Für Android setzte ich Mobile Device Management mit SCEP-Zertifikatsbeantragung über den internen NDES-Dienst ein. Das verwaltete Profil installiert die erforderlichen vertrauenswürdigen CA-Zertifikate und ein Clientzertifikat für den WLAN-Zugang per EAP-TLS. Ich habe mehrere Geräte getestet, auch mit Android-Arbeitsprofilen.')
local('linux-mobile-identity','ru','For Android, I used mobile device management',
'Для Android я использовал MDM с выдачей сертификатов по SCEP через внутренний NDES. Управляемый профиль устанавливает доверенные сертификаты CA и клиентский сертификат, который Android использует для доступа к Wi-Fi по EAP-TLS. Я проверил эту схему на нескольких устройствах, в том числе с рабочими профилями.')
local('linux-mobile-identity','ru','KRDP initially accepted an RDP/TLS connection',
'KRDP сначала устанавливал RDP/TLS-соединение, затем показывал чёрный экран и отключался. Сохранённое RDP-подключение в Windows с полным UPN пользователя Linux и правильным контекстом учётной записи заработало. Я обновил отдельный самоподписанный TLS-сертификат KRDP и проверил вход по SSH с ключом Ed25519 из Windows. Эти учётные данные предназначены для удалённого доступа, а не для аутентификации в Wi-Fi по EAP-TLS.')
local('gateway-automation','de','A tested WireGuard recovery controller',
'Eine getestete automatische WireGuard-Wiederherstellung, versionsabhängige Wartung von OPNsense und dauerhaft gesetzte CPU-Leistungsgrenzen am Heimnetz-Gateway.')
local('gateway-automation','ru','A tested WireGuard recovery controller',
'Проверенное автоматическое восстановление WireGuard, обслуживание OPNsense с учётом версий и сохранение лимитов мощности процессора на домашнем шлюзе.')
local('lab','ru','The host runs Debian 13.8',
'На хосте установлены Debian 13.8 и Proxmox VE 9.3.1. У каждого активного межсетевого экрана есть лабораторное подключение к вышестоящей сети и собственная виртуальная LAN, к которой при необходимости подключаются тестовые клиенты. Последняя проверенная инвентаризация включает 18 виртуальных машин: тринадцать экземпляров межсетевых экранов и маршрутизаторов на двенадцати платформах, два клиента Windows/Linux, а также PacketFence, OpenWISP и Taranac. Обычно во время тестов работают только две или три ВМ.')
local('lab','ru','I have worked with MikroTik CHR',
'Я работал с MikroTik CHR, pfSense CE, Sophos Firewall Home, VyOS, FortiGate VM, OpenWrt, IPFire, NethSecurity, FreeSense, DD-WRT, OPNsense и OpenFW. Две независимые виртуальные машины OPNsense служат для разных лабораторных задач. Проверки установки, управления, DHCP, DNS, NAT и отдельных перенаправлений различаются по платформам. Первоначальные испытания с физическим ноутбуком охватывали одиннадцать экземпляров межсетевых экранов, а не все добавленные позднее ВМ. Единый перечень проверок безопасности и восстановления для всех двенадцати платформ ещё не завершён.')
local('phylan1','ru','A Proxmox hookscript gives one running virtual firewall',
'Скрипт Proxmox подключает внешний ноутбук к одной работающей виртуальной машине межсетевого экрана и отключает тестовый порт при запуске нескольких таких машин.')
local('phylan1','ru','I wanted to test each virtual firewall with a real laptop',
'Я хотел тестировать каждый виртуальный межсетевой экран с физическим ноутбуком через Ethernet, не добавляя отдельную сетевую карту в каждую ВМ и не меняя её сетевые настройки. Хост Proxmox переключает один выделенный тестовый порт между существующими виртуальными LAN.')
local('phylan1','ru',"The host's dedicated test NIC belongs",
'Выделенная сетевая карта хоста подключена к мосту Linux без IP-адреса хоста или шлюза. Временная виртуальная Ethernet-пара соединяет этот мост с мостом LAN выбранного межсетевого экрана. Его подключение к вышестоящей сети остаётся в изолированном лабораторном VLAN за основным шлюзом OPNsense.')
local('phylan1','ru','The laptop receives its network settings',
'Ноутбук получает сетевые настройки от активного межсетевого экрана. В виртуальных машинах не нужно добавлять сетевые карты или мосты.')
local('phylan1','ru','I also checked a changeover between two guests',
'Также я проверил переключение между двумя виртуальными машинами, запуск второй и одновременную работу трёх виртуальных межсетевых экранов. Порт отключался, если работало более одного межсетевого экрана, и подключался снова, когда оставался только один.')
local('bixssenger','ru','I verified the Telegram receiver and rule queries',
'Сейчас в стеке 7 контейнеров. Prometheus собирает метрики сервера и приложений, дашборд Grafana содержит 74 элемента, для BiXssenger настроено 17 отдельных правил оповещения. Я проверил настройки получателя в Telegram и запросы правил, но не имитировал каждое условие срабатывания или сбой доставки.')
local('tacacs-switch-aaa','ru','A central login service makes daily administration easier',
'Центральная служба аутентификации упрощает ежедневное управление, но создаёт зависимость. Ещё нужно документировать и проверить независимое восстановление базы данных и конфигурации. На автоматический переход Omada к локальному входу не буду рассчитывать, пока его поведение не выяснено.')
local('working-notes','ru','I separate a configuration I know is present',
'Я отделяю наличие настройки от подтверждённого поведения. Например, два настроенных LDAPS-сервера полезны, но переключение между контроллерами каталога я описал как работающее только после отключения основного и повторной аутентификации. Точно так же успешные проверки NAT и RDP на виртуальном межсетевом экране не доказывают работу всех его IPS и правил изоляции.')
local('working-notes','de','Some entries in the project indexes',
'Einige Einträge in den Projektübersichten beschreiben den laufenden Aufbau, andere einen konkreten Test oder noch geplante Experimente. Besonders wichtig ist diese Unterscheidung, wenn aus einem früheren Plan später eine funktionsfähige Lösung wurde.')
# English clarity while preserving measurement limits and dates.
select('opnsense','The physical gateway now runs OPNsense',
'The physical gateway now runs OPNsense 26.7.10p2. I checked local patches, configuration persistence across reboots and automatic recovery of the separate WireGuard tunnel to the VPS. This is distinct from the November physical WAN failover tests; a physical transition of the new tunnel remains open.',
'Das physische Gateway läuft jetzt mit OPNsense 26.7.10p2. Ich prüfte lokale Patches, den Erhalt der Konfiguration über Neustarts hinweg und die automatische Wiederherstellung des separaten WireGuard-Tunnels zum VPS. Das ist von den physischen WAN-Ausfalltests im November zu unterscheiden; der physische Wechsel des neuen Tunnels steht noch aus.',
'Физический шлюз теперь работает на OPNsense 26.7.10p2. Я проверил локальные патчи, сохранение конфигурации после перезагрузок и автоматическое восстановление отдельного туннеля WireGuard к VPS. Это отдельный сценарий от ноябрьских физических тестов WAN; физическое переключение нового туннеля ещё предстоит.')
# Fix specific grammar without changing meaning.
for slug,(p,s,ds) in P.items():
    for l,fixes in [('de',DE),('ru',RU)]:
        m=ds[l]['translations']
        for k,v in list(m.items()):
            # Longer replacements take precedence.
            for a,b in sorted(fixes.items(),key=lambda x:-len(x[0])):
                # Avoid accidental substring replacement in official labels or inflected terms.
                if a in v:v=v.replace(a,b)
            v=v.replace('сертификат клиента, которую','сертификат клиента, который')
            v=v.replace('не ,','не,').replace('nicht ,','nicht,')
            m[k]=v
    # Prune keys made obsolete by edits and refresh the source fingerprint.
    write(p,s)
    expected=set(L.units(s))
    for l,d in ds.items():
        d['translations']={k:v for k,v in d['translations'].items() if k in expected}
        d['source_blob']=L.blob_sha(p.read_bytes())
        target=R/'locales'/l/(slug+'.json')
        write(target,json.dumps(d,ensure_ascii=False,indent=2)+'\n')
# Verify that the visible case count and both metadata declarations are in lockstep.
p=R/'security/release_check.py';s=read(p)
anchor="  # Check the corresponding Markdown reading surface and common drift points."
assert anchor in s
s=s.replace(anchor,'''  # Counts in visible text and SEO/social metadata must agree with the actual inventory.
  actual=(SITE/'pages'/'notes.html').read_text('utf-8').count('<article class="mini-card" id=')
  for lang,prefix,phrase in [('en','',f'{actual} troubleshooting cases'),('de','de/',f'{actual} dokumentierte Fehlerfälle'),('ru','ru/',f'{actual} случаев диагностики')]:
    content=(ROOT/'docs'/prefix/'pages'/'notes.html').read_text('utf-8')
    for key in ('name="description"','property="og:description"'):
      m=re.search(r'<meta '+key+r' content="([^"]*)"',content)
      if not m or phrase not in m[1]:
        problems.append(f'Troubleshooting metadata count mismatch: {lang}: {key}')

'''+anchor)
write(p,s)
print('Editorial corrections applied to canonical content and all localized dictionaries')
