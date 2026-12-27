# KIX · 关西国际机场漫游

一款为 Apple 芯片 Mac 制作的离线第一人称漫游游戏。从关西机场站走过露天连桥，穿过 T1 的中庭和安检区，到登机口看飞机起降。也可以去 T2，或从塔台俯瞰两条跑道。

**[下载 macOS 试玩版](https://github.com/YuzYoi/KIX/releases/latest)　·　[从源码构建](#build)　·　[资料目录](References/catalog.json)　·　[MIT](LICENSE)**

![T1 四楼国际出发大厅，游戏内 Metal 渲染截图](Docs/hall.png)

KIX is an offline first-person walkthrough of Kansai International Airport for Apple silicon Macs. It uses C++20, Objective-C++, AppKit and Metal. Blender scripts generate the airport geometry. Press **G** for the guided walk or **M** for the floor map. This is the final source release. Forks are welcome. No further maintenance is planned.

这是非官方的场景重建。以 [2026 年 6 月 2 日第四阶段开业](https://prtimes.jp/main/html/rd/p/000000391.000045236.html)后的 T1 为主要参照。场景以米为单位，眼高 1.65 米。航班来自历史快照，部分尺寸及动线为估计，请勿用于实际出行。项目已结束维护，欢迎自行派生和改进。

## 运行

需要 Apple 芯片和 macOS 26 或更高版本。从[发布页](https://github.com/YuzYoi/KIX/releases/latest)下载 `KIX-0.1.0-macOS-arm64.zip`，解压后打开 KIX.app。游戏离线运行，无需账号。应用采用本地临时签名，未经过 Apple 公证，macOS 可能拦截直接打开。也可以按下文从源码本机构建。

如需核对下载是否完整，将同一发布页的 `SHA256SUMS.txt` 和压缩包放在同一目录，在该目录运行 `shasum -a 256 -c SHA256SUMS.txt`。

## 先走一遍

试玩版打开后直接进入第一人称。低头看地面时没有虚拟身体，地图用方向箭头标出当前位置。

按 **G**，从关西机场站检票口外经过 2F 露天连桥和 Canyon 中庭，乘扶梯上 4F 国际出发大厅。导览继续经过安检、出境审查、国际商业区及北翼列车站，最后返回车站。移动即可接管。按 **4** 直接到出发大厅，按 **8** 到 20 号登机口。

| 想做的事 | 操作 |
|---|---|
| 走动与环视 | WASD 行走，按住 Shift 加速。拖动、双指滑动或方向键环视，指针始终可以移出窗口。⌘, 调整灵敏度。双指环视的方向只在游戏内调整，不改系统滚动设置。 |
| 退出 | Esc 收起面板。点左上角红钮、⌘W 或 ⌘Q 退出。 |
| 看区域、选地点 | 点小地图、按 M 或 Tab 展开楼层图，点锚点直接传送。数字键可直达常用地点。R 复位，E 在站点换乘或选择电梯楼层。 |
| 找柜台或登机口 | ⌘F 打开查找。选「值机」，输入 D12、D19、F15 或 F20，点柜位，再点大号柜号旁的箭头或按回车。也可搜索航司、航班和登机口。 |
| 看飞机 | J 到附近窗边。T、L 在塔台跟拍起飞、落地，再按切换航班。用 +、− 或捏合变焦，窗边最高 8 倍、塔台 48 倍。 |
| 调整画面 | ⌘, 选择画质和声音。H 隐藏界面，F 查看性能，⌃⌘F 切换全屏。 |

| 车站起点 | 展开楼层图 |
| --- | --- |
| ![第一人称小地图](Docs/hud.png) | ![二楼地图与传送点](Docs/map.png) |

## 试玩路线

| 区域 | 可以试走的路线 | 核对依据与范围 |
|---|---|---|
| [T1 国内线](Docs/domCheckin.png) | 2F 值机、托运、安检、店铺和候机区，1F 巴士口、行李提取 | [ANA](https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/)、[JAL](https://www.jal.co.jp/jp/ja/dom/airport/kix/) 与[场景坐标说明](Tools/Blender/domestic.py)。共用登机口按场景时刻分配。 |
| [T1 国际到达](Docs/entryImmigration.png) | 廊桥、到达列车和连廊、检疫、入境审查、提取行李、海关、1F 公共大厅 | [机场到达流程](https://www.kansai-airport.or.jp/flight/route/t1_arr)、[大阪海关第 6–7 页](https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=6)和[转盘定位](Tools/Blender/reclaim_layout.py)。按资料安排功能顺序，间距和通道宽度含估算。 |
| [T2](Docs/t2Gate.png) | Aeroplaza 1F 接驳点按 E 跳过车程。可走国内线和国际线的值机、候机、登机廊、入境及到达路线 | [运营方开业说明](https://www.kansai-airports.co.jp/en/news/e-260401-pressrelease-t2open/)、[机场地图](https://www.kansai-airport.or.jp/en/map)、[场景说明](Tools/Blender/t2.py)。保留 8 月的设施状态，没有沿用 T1 的航班记录。 |

两座航站楼之间用站点切换。自动导览聚焦 T1，其他区域从地图进入。商铺内部、贵宾室、服务设施、门禁和车辆布置的细节有推定。可步行范围不等于建筑总面积，也不能据此推算真实机场的还原百分比。

<a id="build"></a>

## 从源码构建 · Build from source

使用 macOS、Apple 芯片、Xcode 或其命令行工具、Blender 5.3.1、CMake 3.25+ 和原生 arm64 Python 3.9–3.12。机器需要可用的 Metal 设备和图形登录会话。要包含自定义图标，请安装带 `actool` 的完整 Xcode。只装命令行工具时将使用系统默认图标。场景文字使用 macOS 自带的中日韩文及西文字体。已验证的 Python 依赖列在 [requirements.txt](requirements.txt)。

```sh
git clone https://github.com/YuzYoi/KIX.git
cd KIX
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
sh Tools/build.sh
open build/KIX.app
```

- Blender 默认从 `PATH` 或 `/Applications/Blender.app` 查找。也可设置环境变量 `BLENDER` 指向可执行文件。首次构建会导出模型、生成标牌、用 Metal 烘焙光照，再打包、签名和运行测试。无需另找机身、机场网格或参考照片。
- 改动场景或图集后请完整重建。仅改动客户端和运行时着色器时，可用 `sh Tools/build.sh --app-only`。重新构建不会覆盖项目根目录的应用。
- 默认构建只启用第一人称。实验性角色工具保留在源码中，发布包不包含角色网格、人物着色器或私人头像。公开构建采用大阪湾图标，未附本地的机场标志原稿。
- 全套开发测试以 macOS 27.3 系列、Apple M5 为基准。Blender、Python、CMake 与 Xcode 只在开发机需要。若要复现相同环境，建议单独建立虚拟环境，避免混用系统 Python 与其他发行版。

### 工程结构

- [Blender 入口](Tools/Blender/build.py)按米建模，4F 为零标高，+X 指向南翼，+Y 从车站指向 A 跑道，+Z 向上。1F、2F、3F 公共回廊和出境审查分别取 −18.6、−11.7、−5.0、−4.8 m。导出 `Assets/GLB/KIX.glb` 用 Y 向上，渲染坐标为 (x, z, −y)。[14.4 m 开间和 82.8 m 中跨](Tools/Blender/terminal.py)来自原建资料，桥位、柜距和不少标高依照片拟合。
- [资源处理](Tools/Cook/cook.py)生成网格、场景数据和 16 页图集。[离线烘焙](Tools/Bake/)处理天光、间接光、遮蔽与阴影。[资源包](Source/Renderer/Pack.hpp)将 43 项资源按 256 KiB 分页压缩。基础几何、光照和低分辨率预览常驻。[图集管理](Source/Renderer/Atlas.hpp)根据视野、邻近区域和目标地点异步预取高清贴图，离区后回收。[渲染器](Source/Renderer/Renderer.mm)按批次检查近远两套索引范围，能用 16 位局部索引表示时共享原有顶点。先剔除视野外、过远和被遮挡的实例，再对长桁架等密集静态表面按连续三角形分段筛选。相邻可见段合并提交，多实例玻璃保留透明绘制顺序。画面稳定且没有可见运动时复用最终画面，输入、曝光或高清图集变化会恢复绘制。
- [AppKit](Source/App/) 负责玻璃界面和输入，[World](Source/World/World.mm) 按 120 Hz 更新行走、扶梯、电梯和列车，键盘向前步行 2.1 m/s，按住 Shift 逐渐加至 3.6 m/s。[塔台](Tools/Blender/control.py)观景层离地 79 m，A、B 跑道分别长 3,500 和 4,000 m。[交通](Source/World/Traffic.hpp)每 612 秒循环，三架起飞、三架降落。远山依据日本国土地理院 [DEM10B 标高瓦片](https://maps.gsi.go.jp/development/demtile.html)重绘，缩短了远景距离，见[公共数据使用条款](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html)。

## 测试

```sh
ctest --test-dir build -C Release --output-on-failure
python3 -B Tests/FirstPerson.py build/KIX.app
python3 -B Tests/Artwork.py
python3 -B Tests/Runways.py
python3 -B Tests/Approach.py
python3 -B Tests/Streaming.py build/KIX.app
```

测试包括关窗退出、键鼠输入、导览、柜位与登机口查找、跨楼层移动、资源包完整性和碰撞。当前场景的双向走测覆盖 779 条路径、103 个传送点和 224 个值机柜位。通过测试仅代表这些场景内的测例成立。

- 使用完整 Xcode 构建后，在项目根目录运行 `swift Tests/Icon.swift build/KIX.app`，可核对 Finder 实际返回的图标、缩放和边距。脚本按当前源码目录中的图稿检查。
- [帧间隔测试](Tests/Pacing.py)为单独的长时间回放，在接电、保持桌面可见的条件下执行 `python3 -B Tests/Pacing.py build/KIX.app`。约需一小时，包含预热和三次完整导览。使用 3024 × 1964 输出、2268 × 1473 内部分辨率及 4× MSAA。测试检查已显示帧的时间戳，离屏截图不能证明实际帧率。
- 额外的几何和画面检查见 [Tests](Tests/)。照片对齐测试需要自行取得对应原始资料。轮廓对比另需 `rsvg-convert`，离屏影片导出另需 FFmpeg。执行 `KIX_REEL_STATION=1 sh Tools/Preview/render.sh build/KIX.app build/KIX-JR-T1.mp4` 可导出导览的前 69 秒。

## 车站到 T1

![在 T1 一侧回看车站与 D、E 两座露天连桥](Docs/stationBoth.png)

[1994 年《AIRPORT REVIEW》铁道设施篇，第 68–69 页](https://archiveservier-airportreview-s3.s3-ap-northeast-1.amazonaws.com/target/target4/1994%E5%B9%B490%E5%8F%B7/1994%E5%B9%B4_090%E5%8F%B7_%E3%80%8C%E9%89%84%E9%81%93%E6%96%BD%E8%A8%AD%E3%80%8D.pdf)给出公共通道宽 15 m、檐高 18.9 m。站厅外廓约 198 × 63 m，面向 T1 的站名檐面宽约 173 m，站厅前缘到 T1 约 69 m，其中 D、E 两路分开的区段约 43 m。后四项以日本国土地理院[全国最新写真](https://maps.gsi.go.jp/development/ichiran.html)和[最適化ベクトルタイル](https://maps.gsi.go.jp/development/vt.html)为底图旋转、拟合并简化，平面估计误差约 1–2 m。见[坐标控制](Tools/Blender/station_grid.py)和[导出网格复核](Tests/Approach.py)。

[关西机场](https://www.kansai-airport.or.jp/shop-and-dine/culture/ambience)将车站改札至 T1 的二层室外 D、E 通道列为季节布置地点。[2006 年夏季公告第 3 页](https://www.nkiac.co.jp/uploads/news_2006_93_060627_2.pdf#page=3)曾给出当年连廊等处的灯笼档期（7 月 17 日至 9 月 20 日），不能据此推算 2026 年的换装日期。一篇[返程游记](https://note.com/mute_dill8710/n/nb5a10758ec96)记录了车站通道顶上的樱花主题。[运营方照片](https://prcdn.freetls.fastly.net/release_image/45236/382/45236-382-9f76e8860d865f312d0d58c91dcc99a0-1920x1080.jpg)及 [5 月 3 日](https://ameblo.jp/bloominglife3/entry-12965480145.html)、[7 月 19 日](https://commons.wikimedia.org/wiki/File:関西国際空港入口.jpg)、[8 月 12 日](https://ameblo.jp/withmysoul/entry-12976559025.html)的旅客记录支持灯笼布置。场景日期固定为 2026 年 8 月 13 日，参考前一天的日间照片呈现点灯效果。每路六排灯笼、柱距及八款重绘纹样依透视估计，全年换装日程和现场准确件数未确认。

## 值机柜台与航班依据

- **全日空**按 [ANA 官网原稿](https://www.ana.co.jp/common-layout2/images/www2/star_alliance_ver2.svg)保留两个 A、N、双色斜带及星盟图形。D11–14 的状态条参考[关空历史柜台照](https://www.itmedia.co.jp/business/articles/2110/08/news053.html)及 [B20–21 实拍](https://4travel.jp/travelogue/11975629)。[D 岛行头](https://ameblo.jp/cocion/entry-12892128916.html)和托运屏另排。航司列出 [D 或 E 区](https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/international/kix/)，具体柜号为场景安排。
- **中国国际航空**沿用[国航转机指南第 15 页](https://ru.airchina.com/go/2025.12-13/images/infoservice/jptranguide.pdf#page=15)凤凰、英文及八字书法的 32 条矢量路径。[F15](https://ameblo.jp/ryocolatesundae/entry-12874496930.html)是欢迎画面，熊猫按照片重绘。[F20–21](https://4travel.jp/travelogue/11949961#photo_84621500)参照红白航班屏，按场景日期显示 CA858 上海。照片中是另一天的 CA128 北京。
- **设备与分配**参照[改造完工报告第 45、51 页](https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/)，共 192 个人工柜位和 32 台自助托运机。场景另选建 23 台自助值机终端，两代菜单分别参考[白机](https://kamitora.blog.jp/archives/39386780.html)和[蓝机](https://flight-report.com/en/report/76737/air-france-af291-osaka-kix-paris-cdg/)。固定号牌、触控屏、顶置液晶屏和纸卡分材质处理。开关状态、设备坐标、部分航司布局及颜色均含推定。
- [本地航班记录](Assets/Source/Flights.json)取日本时间 2026 年 8 月 13 日的两个截面，出发 14:22、到达 20:14。21 条出发、19 条国际到达、7 条国内到达。T1 国际线场景的 38 个登机口有 17 个停机模型，另有 6 架起降演示机。ANA 的 NH93 和国航 CA857、CA858 可查记录，本版没有这两家航司的三维客机。起降、滑行和机位停靠是分时演示，没有接入实时航迹。旅客暂未启用。

## 设计资料与已知偏差

[基金会项目页](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building/)的 62 个图纸条目对应 61 幅不同的公开图像，另有 35 份照片和 23 份实体模型照片。下表页码按 PDF 从 1 起算，图纸页码对应[皮亚诺合订本](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf)。原图比例只作识别，电子图需重新定标。

| 用途 | 先查哪里 | 可采用的依据 |
|---|---|---|
| 原建结构 | [AIJ 结构论文第 2–3 页](https://www.jstage.jst.go.jp/article/aijt/2/2/2_KJ00003285162/_pdf/-char/ja#page=2)图 2、4、6 与 §3.1，[施工报告第 2 页](https://dl.ndl.go.jp/view/prepareDownload?contentNo=1&itemId=info%3Andljp%2Fpid%2F10437488#page=2)图 1 | 图 6 标出 14.4 m 间距、82.8 m 中跨。4F 地面至屋顶最高点约 20 m。图 4 核对分缝位置。 |
| 屋盖原设计 | [第 73 页 KAN_DW_079](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=73) 1:500、[第 76 页 KAN_DW_086](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=76) 1:250 | 用横剖面定轮廓、标准跨平面定重复方向。按已知跨距缩放，再用另一方向尺寸检查扫描变形。 |
| 中庭与楼层 | [第 80 页 KAN_E_141](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=80) 1:100、[第 62 页 KAN_DW_123](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=62) 和[第 64 页 KAN_DW_125](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=64) 1:1000 | 对齐 2F、4F 轴线和桥口。用[第 39 页 Kan_008](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=39)核对历史北向视角，现有栏杆与铺装另查。 |
| 中庭颜色 | [日建设计原建照片](https://www.daas.jp/a-img/8002-2_XGA.jpg)、[2025 年 7 月发布的到达层实拍](https://ap2types.seesaa.net/article/2025-07-11.html) | 珊瑚粉集中在桥身、楼板边和部分电梯井，另一排井体为黄赭色。车站、天花、玻璃和地面分别调色。照片白平衡不一，保留色差。 |
| 车站与进楼方向 | [JR 第 1 页](https://www.jr-odekake.net/station/img/premises/0622602.pdf)、[南海第 1 页](https://www.nankai.co.jp/sites/default/files/imce/pdf/library/traffic/jikoku/pdf/kansaiairport/kansaiairport_190329.pdf)、[检票口照片](https://www.nankai.co.jp/sites/default/files/2022-12/16_kanku.jpg) | 核对检票口、站厅与 T1 方位。南海图为 2019 年版本，示意图不量距。 |
| 改造方案与动线 | [JATA 第 44、51–54 页](https://static.jata-net.or.jp/wp/wp-content/uploads/jotc/2110webinarbis/kansaiair.pdf#page=44)、[一期回顾第 4–5 页](https://www.mlit.go.jp/koku/content/001578606.pdf#page=4)、[改造剖面](https://prcdn.freetls.fastly.net/release_image/159814/1/159814-1-f88f17d93c8af271b30d7622e14b8caf-3264x1632.jpg?width=1950&height=1350&quality=85%2C65&format=jpeg&auto=webp&fit=bounds&bg-color=fff)、[ANA 动线](https://www.ana.co.jp/guide/prepare/airport-guide/international/kix/images/kix_dep1_250602.gif) | 核对安检区变化及楼层连接。方案和航空公司导览都不能确定扶梯坐标。 |
| 建成外观 | [4F 正视照片](https://www.nankai.co.jp/sites/default/files/2026-01/machi_KansaiAirportTerminal.jpg)、[四月效果图](https://prcdn.freetls.fastly.net/release_image/45236/378/45236-378-1142c4eae115b858f8458eabd02f754b-1783x1268.png?width=1950&height=1350&quality=85%2C65&format=jpeg&auto=webp&fit=bounds&bg-color=fff)、[六月开业实景](https://prcdn.freetls.fastly.net/release_image/45236/391/45236-391-2b8f47a7f416480cd8c9124011b8d74c-2000x1333.jpg?width=1950&height=1350&quality=85%2C65&format=jpeg&auto=webp&fit=bounds&bg-color=fff) | 4F 照片日期待核，只校对桁架与膜顶。商业区优先用索引中 `phase4_2` 至 `phase4_5` 的实景确认店招、吊顶与导视，仅限入镜范围。 |

**两处图档问题。** [第 111 页 A6134](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=111) 和[第 112 页 A6135](https://www.fondazionerenzopiano.org/en/project/kansai-international-airport-passenger-terminal-building.pdf#page=112)的轴线标注覆盖 189–209 和 209–232，公开图像却相同。这两段先共用概略体量，取得独立立面依据后再定尺。照片 Kan_005 有两个视角，按合订本第 37、38 页区分。

## 授权与来源

原创软件和文档采用 [MIT 许可证](LICENSE)。航司与商业标志、第三方图形、地图、航班资料和角色形象等的权利归各自权利人，详见 [NOTICE](NOTICE)。项目无任何机场、铁路或航空公司官方背书。

建筑与照片索引包含 225 条原始资料记录。仓库仅收录其链接、页码、摘要和校验值。完整原件、私人参考图、构建中间产物和测试录像均未发布。
