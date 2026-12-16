# Свой бот для Silkroad Online: бриф для Claude Code

Собрано 16.12.2026. Код OasisBot изучен на версии `2026-12-10` (коммит `84fc7e6`).
Пометка «проверить» означает, что факт не подтверждён и его нельзя считать верным.

## 1. Задача

Сделать личного бота для приватного сервера Legion SRO. По возможностям он должен
быть близок к phBot, sBot и mBot, но построен на открытом коде.

**Решение:** берём OasisBot и дорабатываем. Это живое продолжение RSBot на C#.
Сеть, шифрование, чтение файлов игры, навигация, кач и лут в нём уже есть.

**Порядок доработок:**
1. Если хватает Python API, пишем плагин на Python.
2. Если нет, пишем отдельный плагин на C#.
3. Ядро (`Library/RSBot.Core`) меняем в последнюю очередь.

## 2. Правила для Claude Code

- Сначала прочитай `AGENTS.md` в корне проекта и следуй ему.
- Перед новой функцией проверь, нет ли её уже. Покажи план и жди согласия.
- Одна функция за раз, отдельной веткой и коммитом.
- Не выдумывай опкоды и структуры пакетов. Источник: код OasisBot, SilkroadDoc
  или лог с самого сервера. Если данных нет, так и скажи.
- Не декомпилируй phBot, sBot и mBot и не используй их взломанные версии.
  Их публичные гайды годятся только как список возможностей.
- Не обходи античит. В репозитории есть модули для XIGNCODE: не расширяй их и не
  подгоняй под Legion. Если защита не пускает бота, остановись и сообщи.
- Пароли и токены не должны попадать в git и в логи.
- Проверку в игре делает человек, на запасном персонаже.

## 3. Ограничения сервера

Сайт: https://www.lsro.eu | Правила: https://www.lsro.eu/?page=rules
Discord: https://discord.gg/Da2esHs (ссылка из каталога, сверить с сайтом)

| Правило | Что это значит для бота |
|---|---|
| №25: нельзя ботить на спавнах уников | Следит сам игрок, ограничений в боте нет |
| №43: бан за скрипты на Hunter и Thief | Не запускать в этих профессиях |
| №24: до 6 аккаунтов одновременно | Жёсткий предел в менеджере окон |
| №38: бан за прокси и VPN | Не добавлять внешние прокси. См. вопрос ниже |
| №49: запрет на «bot selling or buying» | Формулировка неясная, уточнить |
| Tower Defense: за бота кикают | Не запускать на этом событии |
| FW, Job War, BA, CTF: один персонаж | Не заводить туда вторых персонажей |

Рейты: EXP x100, SP x100, Drop x20. Версия клиента публично не указана.

**Спросить у админов до начала работы:**
1. Разрешены ли OasisBot/RSBot и самописные боты?
2. Можно ли играть без клиента (clientless)?
3. Бот работает как локальный посредник на том же компьютере. Попадает ли это
   под правило №38 или оно только про смену IP?
4. Что именно запрещает правило №49? Касается ли оно закупки банок у NPC?
5. Какая версия клиента: vSRO 188, 193, 274 или другая?

## 4. Этап 0: проверка совместимости

Код не писать, пока не пройден этот этап.

1. Скачать готовую сборку: https://github.com/Silkroad-Developer-Community/OasisBot/releases
2. Указать `sro_client.exe` из папки Legion.
3. Выбрать тип клиента. Документация советует для большинства приваток Vietnam,
   вариантов три. Если не подошёл один, пробовать другой.
4. Отметить, что работает:
   - [ ] клиент запускается через бота
   - [ ] проходит логин и выбор персонажа
   - [ ] верно видны HP, MP, уровень, инвентарь
   - [ ] видны мобы рядом, координаты совпадают с игрой
   - [ ] бот ходит, бьёт моба, подбирает лут
   - [ ] бот сам доходит до города и обратно

Если вход не проходит, сохранить лог из `User/Logs` и определить причину:
не тот тип клиента, изменённые пакеты или защита. В последнем случае стоп.

## 5. Сборка из исходников (Windows)

```powershell
winget install Microsoft.DotNet.DesktopRuntime.8 --architecture x86
winget install Microsoft.DotNet.SDK.8
winget install Microsoft.VisualStudio.BuildTools --override "--wait --quiet --add Microsoft.VisualStudio.Workload.VCTools --add Microsoft.VisualStudio.Workload.ManagedDesktopBuildTools --includeRecommended"
git clone --recursive https://github.com/Silkroad-Developer-Community/OasisBot.git
cd OasisBot
dotnet restore
powershell -ExecutionPolicy Bypass .\scripts\build.ps1 -DoNotStart
```

- `--recursive` обязателен: интерфейс SDUI лежит в подмодуле.
- Собирать скриптом, а не `dotnet build`. Платформа x86, .NET 8, WinForms.
- Результат: `Build\OasisBot.exe`. Ошибки сборки: `build.log`.
- Флаги скрипта: `-Clean`, `-Configuration`, `-DoNotStart`.
- Автотестов в проекте я не нашёл. Новую логику выносить в чистые функции и
  покрывать тестами.

Запуск с параметрами: `--profile`, `--account`, `--character`, `--launch-client`,
`--launch-clientless`, `--headless`.

## 6. Карта кода

| Что нужно | Где смотреть |
|---|---|
| Подключение, посредник между клиентом и сервером | `Library/RSBot.Core/Network/Socket` |
| Разбор входящих пакетов | `Library/RSBot.Core/Network/Handler/Agent` |
| Перехват пакетов | `Library/RSBot.Core/Network/Hooks` |
| Шина событий | `Library/RSBot.Core/Event/EventManager.cs` |
| Лут, скиллы, закупка, спавны, скрипты | `Library/RSBot.Core/Components` |
| Чтение pk2 | `Library/RSBot.FileSystem` |
| Навигация | `Library/RSBot.NavMeshApi` |
| Основной цикл кача | `Botbases/RSBot.Training/Bot/Botbase.cs` |
| Блоки кача (атака, баффы, лут, цель, поход в город) | `Botbases/RSBot.Training/Bundle` |
| Другие режимы | `Botbases/RSBot.Lure`, `RSBot.Trade`, `RSBot.Alchemy` |
| Плагины | `Plugins/*`; простой образец: `RSBot.Statistics` |
| Python | `Plugins/RSBot.Python` |
| Скрипты городов | `Dependencies/Scripts/Towns` |

**Порядок одного шага кача:** защита → воскрешение → баффы → баффы группы → лут →
выбор цели → берсерк → атака → движение.

**Команды скриптов:** `move`, `wait`, `teleport`, `buy`, `store`, `repair`,
`supply`, `cast`, `dismount`, `area`, `buy-goods`.

**Плагин на C#:** `IPlugin` (логика) и `IPluginView` (вкладка). Новый режим бота:
`IBotbase` и `IBotbaseView`. Обработчик пакета: `IPacketHandler` с полями
`Opcode`, `Destination` и методом `Invoke`.

**Полезные события:** `OnEnterGame`, `OnLoadCharacter`, `OnPlayerDied`,
`OnAgentServerDisconnected`, `OnTeleportStart`, `OnTeleportComplete`,
`OnSpawnMonster`, `OnDespawnEntity`, `OnUpdateHPMP`, `OnUpdateInventoryItem`,
`OnPickupItem`, `OnPickupGold`, `OnStartBot`, `OnStopBot`, `OnPartyRequest`.

Имя события и число параметров должны совпасть точно: при несовпадении подписчик
просто не вызывается, без ошибки. Параметры смотреть в месте вызова `FireEvent`.

## 7. Python API

Плагин: один файл `.py` в `Build/Data/Python/Plugins`. Бот сам создаёт там
`OasisBot.pyi` со списком функций, его и считать актуальной справкой.
Импорт: `from OasisBot import get_character, log`.

| Группа | Функции |
|---|---|
| Управление | `start_bot`, `stop_bot`, `log`, `send_server`, `send_client` |
| Мир | `get_character`, `get_position`, `get_monsters`, `get_players`, `get_npcs`, `get_party` |
| Скиллы | `get_skills`, `get_active_skills`, `get_mastery` |
| Вещи | `get_inventory`, `get_storage`, `get_guild_storage`, `get_pet_storage`, `get_job_pouch` |
| Кач | `set_training_area`, `set_training_position`, `set_training_script`, `get_training_area`, `get_training_areas`, `get_training_position`, `get_training_script`, `move_to` |
| Прочее | `get_quests`, `GUI`, `get_config_dir`, `get_config_path`, `get_log_dir`, `get_log_path`, `get_plugin_dir`, `get_python_dir` |

| Колбэк | Когда вызывается |
|---|---|
| `on_load()`, `on_unload()` | включение и выключение плагина |
| `on_enter_game()` | вход в игру |
| `on_disconnect()` | обрыв связи |
| `on_teleported(stage)` | 1 = начало, 2 = конец |
| `event_loop()` | примерно раз в 500 мс |
| `on_packet_from_server(opcode, data)` | `opcode` вида `"0x3056"`, `data` в hex через пробел |
| `on_packet_from_client(opcode, data)` | то же самое, от клиента |

Что учесть:
- Плагины выполняются по очереди. Сеть и ожидания выносить в отдельный поток.
- У мобов, игроков и NPC координаты и HP приходят строками, у персонажа числами.
- До входа в игру `get_character()` возвращает пустой словарь.
- `magic_options` и `attributes` в исходном OasisBot всегда были пустыми. В этой
  копии исправлено в `API.Inventory.cs`.

## 8. Протокол: основа

Справочник: https://github.com/DummkopfOfHachtenduden/SilkroadDoc/wiki
(архив, только чтение). Если он расходится с логом сервера, прав лог.

- Клиент подключается к Gateway (патч, список серверов, логин), затем к Agent (игра).
- Заголовок пакета 6 байт: размер (2), опкод (2), счётчик (1), контрольный байт (1).
- Соединение начинается с обмена ключами `0x5000`, подтверждение `0x9000`.
  Шифрование Blowfish. Большие сообщения делятся на части `0x600D`.
- Обычно запрос `0x7xxx` получает ответ `0xBxxx`, а `0x3xxx` сервер шлёт сам.

| Действие | Запрос | Ответ или событие |
|---|---|---|
| Патч | `0x6100` | `0xA100` |
| Список серверов | `0x6101` | `0xA101` |
| Логин Gateway | `0x6102` | `0xA102` |
| Вход на Agent | `0x6103` | `0xA103` |
| Выбор персонажа | `0x7001` | `0xB001` |
| Движение | `0x7021` | `0xB021` |
| Чат | `0x7025` | `0xB025`, входящие `0x3026` |
| Операции с инвентарём | `0x7034` | `0xB034` |
| Использовать предмет | `0x704C` | `0xB04C` |
| Починка | `0x703E` | `0xB03E` |
| Телепорт | `0x705A` | `0xB05A` |
| Создать группу, пригласить | `0x7060`, `0x7062` | `0xB060`, `0xB062` |
| Действие (атака, скилл, подбор) | `0x7074` | структуру брать из кода OasisBot |
| Каст: начало, конец | нет | `0xB070`, `0xB071` |
| Бафф: добавлен, снят | нет | `0xB0BD`, `0xB072` |
| Состояние объекта | нет | `0x30BF` |
| Опыт | нет | `0x3056` |

## 9. Данные игры

- Данные лежат в архивах `.pk2` в папке клиента (`Media.pk2` и другие). Названия
  предметов, скиллов и мобов брать оттуда: у кастомного сервера они свои.
- Архивы только читать. Изменённый клиент может не пройти проверку.
- Форматы: https://github.com/DummkopfOfHachtenduden/SilkroadDoc/wiki/Formats
- `.nvm`: навигация по поверхности, один файл на регион. `.dof`: подземелья.
- Координаты левосторонние, ось Y направлена вверх.

## 10. Что делать и в каком порядке

«Есть» значит, что модуль есть в коде. Работает ли он на Legion, покажет этап 0.

| № | Функция | В OasisBot | Готово, когда |
|---|---|---|---|
| 1 | Кач в радиусе, выбор цели | есть | 2 часа без застреваний |
| 2 | Банки, баффы, пилюли | есть | HP не падает ниже порога без реакции |
| 3 | Фильтр лута | есть | нужное поднято, редкое не продано |
| 4 | Поход в город и обратно | есть | 5 циклов подряд без участия |
| 5 | Перезаход после дисконнекта | есть | сам вошёл и продолжил кач |
| 6 | Уведомления в Telegram | плагин приложен | пришли все типы сообщений |
| 8 | Условия «если, то» | не нашёл | правило из файла срабатывает |
| 9 | Фильтр вещей по статам | API исправлен, писать | вещь с нужным статом отложена |
| 10 | Группа, лур | есть | группа собирается по списку |
| 11 | Алхимия | есть | останавливается на заданном плюсе |
| 12 | Сводка по всем окнам | отдельный менеджер, доступность проверить | видно уровень и состояние каждого |

**Надёжность, для всех функций:**
- у каждого ожидания есть тайм-аут;
- застрял: обойти, затем свиток возврата, затем стоп и уведомление;
- три смерти за 10 минут: остановиться;
- случайные паузы не нужны, а вот лимит частоты пакетов нужен.

## 11. Ссылки

**Основа**
- OasisBot: https://github.com/Silkroad-Developer-Community/OasisBot
- Документация: https://silkroad-developer-community.github.io/OasisBot/
- Менеджер окон OasisBot-Manager: на него ссылается документация, но 16.12.2026
  страница не открылась. Искать в Discord проекта.
- Discord проекта: https://discord.gg/FEmNcz7QwP
- Оригинальный RSBot (myildirimofficial/RSBot) 16.12.2026 не открылся. В истории
  OasisBot есть коммит «DMCA» от мая 2026, причина неизвестна. Сделать свою копию
  репозитория OasisBot сразу.

**Протокол и сеть**
- Опкоды Agent: https://github.com/DummkopfOfHachtenduden/SilkroadDoc/wiki/Agent-packets
- Опкоды Gateway: https://github.com/DummkopfOfHachtenduden/SilkroadDoc/wiki/Gateway-packets
- Шифрование: https://github.com/DummkopfOfHachtenduden/SilkroadDoc/wiki/Silkroad-Security
- silkroad-net (C++ и .NET): https://github.com/zilkra/silkroad-net
- EasySSA, журнал пакетов: https://github.com/Dentrax/EasySSA

**Файлы и навигация**
- SRO.PK2API: https://github.com/JellyBitz/SRO.PK2API
- NVMTerrainExtractor: https://github.com/JellyBitz/NVMTerrainExtractor
- go-sro-fileutils: https://github.com/ferdoran/go-sro-fileutils
- Формат .nvm: https://github.com/DummkopfOfHachtenduden/SilkroadDoc/wiki/JMXVNVM

**phBot: только как список возможностей**
- Все страницы гайда: https://guide.phbot.org/llms.txt
- Плагины phBot: https://projecthax.gitbook.io/
- Кач: https://guide.phbot.org/phbot/training-area.md
- Город: https://guide.phbot.org/phbot/town.md
- Лут: https://guide.phbot.org/phbot/pick-filter.md
- Защита: https://guide.phbot.org/phbot/protection.md
- Условия: https://guide.phbot.org/phbot/conditions.md

**Сообщество**
- elitepvpers: https://www.elitepvpers.com/forum/sro-coding-corner/
  Чужие `.exe` и `.dll` с форумов не запускать.

По sBot и mBot хорошей открытой документации не нашлось, про vBot для Silkroad
не нашлось ничего. Их функции в основном те же, что в списке выше.

## 12. Лицензия

OasisBot под AGPL-3.0. Для себя менять можно свободно. При передаче бота другим
нужно дать и исходный код под той же лицензией, сохранив указание авторов.
У остальных репозиториев проверять файл LICENSE, прежде чем брать код.

## 13. Как идёт работа

- Репозиторий: https://github.com/dsddoc/dsdbotsilk, рабочая ветка `my-bot`.
- Тип клиента для Legion: Vietnam, вход проверен 16.12.2026.
- Бот нужен и для других серверов: правила конкретного сервера в код не зашивать.
- Сборка в GitHub Actions (`my_build.yml`) после каждой правки. Архив лежит внизу
  страницы запуска, в разделе Artifacts. На компьютере ничего не собираем.
- Свои плагины лежат в `MyPlugins`, сборка кладёт их в `Data/Python/Plugins`.
- Репозиторий публичный: папку `User`, пароли и токены сюда не загружать.
