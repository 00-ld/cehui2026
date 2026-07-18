// 生成智孪安澜平台项目书 .docx
// 格式：一级标题二号黑体居中、二级三号黑体靠左、正文五号宋体
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, HeadingLevel, BorderStyle, WidthType, ShadingType,
  TableOfContents, PageBreak, LevelFormat
} = require('docx');

// 字号(半磅)：二号22pt=44, 三号16pt=32, 小四12pt=24, 五号10.5pt=21
const FONT_H1 = "黑体", SIZE_H1 = 44;
const FONT_H2 = "黑体", SIZE_H2 = 32;
const FONT_BODY = "宋体", SIZE_BODY = 21;
const FONT_TBL = "宋体", SIZE_TBL = 21;

// 三线表边框：顶线/底线粗，表头下线细，无竖线
const TOP_BOTTOM_BORDER = { style: BorderStyle.SINGLE, size: 12, color: "000000" }; // 顶线底线 1.5pt
const HEADER_BORDER = { style: BorderStyle.SINGLE, size: 6, color: "000000" };       // 表头下线 0.75pt
const NIL = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
// 表格整体边框：仅顶/底，左右及内部竖线无
const tableBorders = { top: TOP_BOTTOM_BORDER, bottom: TOP_BOTTOM_BORDER, left: NIL, right: NIL, insideHorizontal: NIL, insideVertical: NIL };
const cellMargins = { top: 60, bottom: 60, left: 100, right: 100 };

// 正文段落
function P(text, opts = {}) {
  return new Paragraph({
    alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { line: 360, before: 0, after: 60 },
    indent: opts.noIndent ? undefined : { firstLine: 420 },
    children: [new TextRun({ text, font: FONT_BODY, size: SIZE_BODY })]
  });
}
// 正文含多个run（支持加粗）
function PR(runs, opts = {}) {
  return new Paragraph({
    alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { line: 360, before: 0, after: 60 },
    indent: opts.noIndent ? undefined : { firstLine: 420 },
    children: runs.map(r => new TextRun({ text: r.t, bold: !!r.b, font: FONT_BODY, size: SIZE_BODY }))
  });
}
// 一级标题
function H1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    alignment: AlignmentType.CENTER,
    spacing: { before: 360, after: 240 },
    children: [new TextRun({ text, bold: true, font: FONT_H1, size: SIZE_H1 })]
  });
}
// 二级标题
function H2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    alignment: AlignmentType.LEFT,
    spacing: { before: 200, after: 120 },
    children: [new TextRun({ text, bold: true, font: FONT_H2, size: SIZE_H2 })]
  });
}
// 三级标题（小三号黑体靠左）
const FONT_H3 = "黑体", SIZE_H3 = 30;
function H3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    alignment: AlignmentType.LEFT,
    spacing: { before: 160, after: 80 },
    children: [new TextRun({ text, bold: true, font: FONT_H3, size: SIZE_H3 })]
  });
}
// 居中无缩进段落（用于公式）
function C(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { line: 360, before: 60, after: 60 },
    children: [new TextRun({ text, font: "Cambria Math", size: SIZE_BODY })]
  });
}
// 表格单元格（三线表：表头行有上下线，数据行无边框，无填充色）
function cell(text, opts = {}) {
  let cellBorders;
  if (opts.head) {
    // 表头：顶线(粗) + 表头下线(细)，左右无
    cellBorders = { top: TOP_BOTTOM_BORDER, bottom: HEADER_BORDER, left: NIL, right: NIL };
  } else {
    // 数据行：全部无边框（靠表格整体底线收尾）
    cellBorders = { top: NIL, bottom: NIL, left: NIL, right: NIL };
  }
  return new TableCell({
    borders: cellBorders,
    width: { size: opts.w, type: WidthType.DXA },
    margins: cellMargins,
    children: [new Paragraph({
      alignment: opts.align || AlignmentType.LEFT,
      spacing: { line: 300, before: 0, after: 0 },
      children: [new TextRun({ text, bold: !!opts.head, font: FONT_TBL, size: SIZE_TBL })]
    })]
  });
}

// ============ 内容构建 ============
const children = [];

// 封面标题
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { before: 2400, after: 480 },
  children: [new TextRun({ text: "智孪安澜——融合多源感知、扩散溯源与疏散决策的化工园区数字孪生平台", bold: true, font: "黑体", size: 44 })]
}));
children.push(new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { before: 240, after: 240 },
  children: [new TextRun({ text: "项目书", bold: true, font: "黑体", size: 44 })]
}));
children.push(new Paragraph({ children: [new PageBreak()] }));

// 目录
children.push(new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 240, after: 240 },
  children: [new TextRun({ text: "目  录", bold: true, font: "黑体", size: SIZE_H1 })]
}));
children.push(new TableOfContents("目录", { hyperlink: true, headingStyleRange: "1-3" }));
children.push(new Paragraph({ children: [new PageBreak()] }));

// 第一章
children.push(H1("第一章  需求分析"));
children.push(P("当前中小型化工园区在危险气体安全管控中普遍面临人工巡检效率低、泄漏预警滞后、应急处置智能化程度不足、安全管理成本偏高等突出问题；危险气体泄漏事故时有发生，一旦发现与处置迟缓，极易造成人员伤亡、环境污染与重大经济损失，亟需面向中小园区场景的轻量化、低成本、易部署的智能化安全管控方案。然而，市面现有方案两端失衡：传统监控系统功能单一，难以覆盖扩散仿真、泄漏溯源与应急疏散等核心环节；大型工业安全平台虽功能完备，但造价高昂、部署复杂、运维门槛高，均不适用于中小型园区的实际条件[1]。针对上述问题，本项目据此研发。"));
children.push(P("本项目面向园区安全管理员、应急指挥人员与一线巡检人员，以危险气体扩散仿真、泄漏源反演溯源与园区数字孪生可视化为核心，整合气体浓度监测、泄漏源估计定位、多场景扩散模拟、智能疏散路径规划与园区精细化可视化等一体化能力，具有响应快速、部署简便、成本可控、运行稳定的特点。系统首期支持CO、O2、NH3、CH4四类典型危险气体，可在给定气象与泄漏参数条件下估计泄漏源位置、预判气体扩散趋势，并随浓度场变化动态更新疏散路径，显著提升园区气体安全防控与应急处置效率，为中小型化工园区构建智能化安全管控防线提供有效支撑。"));

// 竞品表
children.push(PR([{ t: "表1-1 竞品分析", b: true }], { noIndent: true }));
const colW = [2300, 2300, 2300, 2460];
const compHead = ["对比维度", "中科九衡气体监测预警平台", "XKCON祥控气体监测预警系统", "本作品"];
const compRows = [
  ["适用场景", "化工园区有毒有害气体监测预警", "化工园区多因子气体监测预警", "中小型化工园区气体安全管控"],
  ["监测气体种类", "有毒有害气体", "CO、CO₂、CH₄、H₂S、O₂、NH₃等多因子", "CO、O₂、NH₃、CH₄四类气体"],
  ["扩散仿真", "以监测预警为主", "以监测预警为主", "PINN物理锚定扩散仿真，输出浓度场"],
  ["泄漏源溯源", "预警提示为主", "预警提示为主", "EKI+粒子滤波反演泄漏源+置信区间"],
  ["应急疏散路径", "未提供", "未提供", "D* Lite动态重规划+高危区阻断"],
  ["数字孪生三维", "平台化展示", "平台化展示", "SuperMap 1:1三维大屏"],
  ["部署方式", "平台部署", "平台+监测设备部署", "Docker一键编排，部署简便"],
];
children.push(new Table({
  borders: tableBorders,
  width: { size: 9360, type: WidthType.DXA },
  columnWidths: colW,
  rows: [
    new TableRow({ tableHeader: true, children: compHead.map((t, i) => cell(t, { head: true, w: colW[i] })) }),
    ...compRows.map(r => new TableRow({ children: r.map((t, i) => cell(t, { w: colW[i] })) }))
  ]
}));
children.push(P("差异化说明：上述同定位产品在多因子气体监测与平台化预警方面较为成熟，但在扩散仿真、泄漏源反演与应急疏散路径规划等核心算法能力上相对薄弱。本作品以PINN扩散仿真、EKI与粒子滤波双通道溯源、D* Lite动态逃生规划为核心算法，结合基于国家标准的监控点位智能布局与SuperMap数字孪生大屏，实现了从浓度场仿真、泄漏源反演到应急疏散规划的完整业务闭环，在保持轻量化部署的同时补足中小园区在扩散溯源与智能疏散方面的能力空白。"));

// 第二章
children.push(H1("第二章  概要设计"));
children.push(P("本系统采用分层递进的架构设计，整体划分为感知层、传输层、平台层、算法引擎层、数字孪生层与页面展示层，各层级分工明确、协同联动，实现化工园区危险气体从数据采集到智能管控的全链路闭环。"));
children.push(H2("2.1 总体架构"));
const layers = [
  ["感知层", "作为系统的数据采集与现场执行终端，目标由气体传感器、阿克曼巡检小车与各类监控设备等硬件组成，负责采集园区内气体浓度、现场影像与设备运行状态等多源数据；考虑到中小园区现实条件，当前阶段尚未接入真实硬件连续采集链路，气体读数以仿真采样、手工观测与巡检图片识别结果承接，并统一标注数据来源与质量状态，为后续分析与处理提供可追溯的基础数据支撑。"],
  ["传输层", "基于Nginx统一反向代理与RESTful接口构建数据传输链路，前端、Java业务后端、Python算法服务与数据库之间采用统一JSON响应协议通信，并通过请求级requestId实现从前端到后端、算法服务与日志的全链路追踪，保障数据传输的实时性、完整性与可观测性。"],
  ["平台层", "是系统的业务支撑中心，集成Vue3前端、Spring Boot与Python（FastAPI）双后端、MySQL数据库与SuperMap iPortal平台，承担页面服务、数据存储与园区三维建模支撑等核心业务逻辑，为算法引擎与上层应用提供稳定的数据与服务支撑。"],
  ["算法引擎层", "是系统的智能决策核心，部署了以经典高斯烟羽-烟团扩散公式为物理基准、融合物理信息神经网络（PINN）代理与条件化平流-扩散的气体扩散仿真模型，基于集合卡尔曼反演（EKI）与改进粒子滤波的泄漏源反演溯源算法，D* Lite动态逃生路径规划，YOLO11m巡检图像人员识别，以及基于国家标准的监控点位规则约束布局方法，实现泄漏溯源、扩散模拟、应急路径规划等关键能力；CFD流体仿真作为后续高保真验证方向预留扩展。"],
  ["数字孪生层", "基于平台层与算法引擎的输出，优先接入已建设的SuperMap iPortal数字大屏构建园区三维可视化模型，并预留Three.js原生三维场景能力，实现物理园区与数字空间的实时映射。"],
  ["页面展示层", "以Web端可视化平台为载体，面向园区安全管理员、应急指挥人员提供直观的操作界面，集成登录注册、数字园区可视化、智慧地图泄漏溯源、预警与智巡、厂区监测及人员管理等功能，助力管理人员实现集中管控、远程监控与快速应急决策。"],
];
layers.forEach(([k, v]) => {
  children.push(new Paragraph({
    numbering: { reference: "layerList", level: 0 },
    spacing: { line: 360, after: 60 },
    children: [
      new TextRun({ text: k + "：", bold: true, font: FONT_BODY, size: SIZE_BODY }),
      new TextRun({ text: v, font: FONT_BODY, size: SIZE_BODY })
    ]
  }));
});
children.push(H2("2.2 功能模块层次结构"));
children.push(P("结合总体架构与需求分析结果，将系统划分为五个核心功能模块，各模块相互关联、协同工作，构成完整的安全管控体系。"));
children.push(PR([{ t: "基础模块：", b: true }, { t: "负责用户、权限、设备、日志、登录等基础管理工作，保障系统安全稳定运行。" }], { noIndent: true }));
children.push(PR([{ t: "展示与可视化模块：", b: true }, { t: "基于数字孪生技术搭建园区1:1高精度三维模型，还原园区建筑、设备、管线等空间布局，构建“化工园区整体—厂房局部—设备细节”三个层次并融合于统一数字大屏，支持缩放、漫游、定位、设备查看等交互，与实时监测联动，为监管与应急提供沉浸式可视化支撑。" }], { noIndent: true }));
children.push(PR([{ t: "安全检测模块：", b: true }, { t: "通过YOLO11m对巡检小车上传的现场图像进行人员识别，检测危险区域人员闯入行为实现预警；视频流连续识别作为后续扩展方向。" }], { noIndent: true }));
children.push(PR([{ t: "扩散仿真与溯源模块：", b: true }, { t: "系统核心模块，聚焦化工园区危险气体泄漏的精准仿真与源头定位。模块以高斯烟羽-烟团扩散公式为物理基准，采用融合PINN代理与条件化平流-扩散的扩散仿真模型，在地图边界、障碍物硬阻挡、道路通道与浓度阈值约束下模拟泄漏扩散过程，以氨气为介质经CFD仿真对比验证；在此基础上遵循国家标准规划监控点位，结合EKI与改进粒子滤波反演泄漏源头位置、源强与置信区间，为应急处置提供决策依据。" }], { noIndent: true }));
children.push(PR([{ t: "智能巡检模块：", b: true }, { t: "负责无人巡检小车的任务下发、异常处理、气体监控与位置显示，实现自动化巡检，并通过手动预警方式模拟预警场景。" }], { noIndent: true }));
children.push(H2("2.3 模块调用关系"));
children.push(P("系统采用事件驱动+统一调度模式，以平台层后端服务为核心实现各模块有序联动。"));
children.push(P("感知层数据（传感器读数、小车位置、巡检图像）上传后，先由气体监测与预警模块进行阈值判断，正常数据存入数据库，异常数据立即触发预警。"));
children.push(P("预警事件触发后，预警信息同步推送至扩散仿真与溯源模块，启动多模型联动：首先调用扩散仿真模型结合气象与泄漏参数生成全局浓度场，进而调用基于EKI与改进粒子滤波的溯源模型反演泄漏源头，最后调用D* Lite路径规划算法结合危险区域分布完成逃生路径规划，实现多模型高效协同；YOLO11m识别到危险区域人员闯入后联动预警与可视化模块告警。"));
children.push(P("所有模块的用户操作、设备状态、日志信息统一由系统管理模块进行权限校验与数据维护，各模块结果统一汇聚至Web可视化模块，为管理员提供一站式展示与操作入口。"));

// 第三章
children.push(H1("第三章  详细设计"));

children.push(H2("3.1 界面详细设计"));
children.push(H3("3.1.1 整体页面与顶部栏"));
children.push(P("用户在登录页完成身份认证后进入系统主界面，页面整体采用“顶部导航栏+下方内容区”布局：顶部展示可切换页面的导航入口、退出登录按钮及用户信息，下方显示当前业务界面。顶部栏右侧设刷新、全屏、主题设置三个辅助按钮，主题设置支持夜间模式切换，便于长时间值守。"));
children.push(H3("3.1.2 首页与数字园区"));
children.push(P("首页采用“核心指标—监测趋势—快捷操作”三段式布局，顶部核心指标栏展示园区企业总数、在运设备数、待处理预警、设备在线率等指标，绿红标注增减并以大字号突出；中部展示7日预警类型分布饼图与VOCs浓度趋势折线图；底部设快捷操作区与园区公告。数字园区基于数字孪生构建1:1高精度三维模型，含基地总览、区域情况、实时监控、基地管理四个模块，支持下钻查看“园区整体—厂房局部—设备细节”三个层次模型及设备爆炸分解模型，三维场景支持缩放、漫游、定位并与实时监测联动。"));
children.push(H3("3.1.3 智慧地图"));
children.push(P("智慧地图是系统核心业务页面，采用“左侧参数调整栏+中间二维地图+右侧结果栏”三栏式布局。参数调整栏支持扩散参数（气体类型、源强、风速风向、稳定度等）与溯源参数（候选区域、粒子数、迭代轮数）调整，并可设置泄漏点位与规划逃生路径。中间二维地图基于真实园区底图绘制，支持浓度热力图、逃生路线、监控点位智能布局、泄漏点位精准溯源四种模式切换。右侧结果栏实时展示路径规划与溯源结果，实现“扩散模拟—实时监控—泄漏溯源—逃生规划”业务闭环。"));
children.push(H3("3.1.4 实时预警与智巡监测"));
children.push(P("实时预警页面由预警历史记录、区域预警统计柱状图与气体泄漏等级标准三部分组成，底部展示依据国家标准划分的CO、O2、NH3、CH4四类气体泄漏等级（安全、预警、危险、极高危险），重点监控区域可下钻至详细监控页。智巡监测页面展示4辆巡检小车检测信息及二维地图实时位置，支持手动预警模拟与重置，点击小车可进入详情页查看浓度曲线、轨迹与视频回放，确认处理后预警入库并重置状态。"));
children.push(H3("3.1.5 厂区图像巡检与人员管理"));
children.push(P("厂区图像巡检页面通过导入巡检小车上传的现场图像，调用YOLO11m进行人员检测，结果在右侧实时显示检测时间、人数与位置，视频流连续识别为后续扩展。人员信息管理分为管理员与员工两个子模块，均支持分页查询、条件搜索与增删改查，员工信息与逃生路径规划模块联动。"));

children.push(H2("3.2 数据库设计"));
children.push(P("系统采用MySQL 8.0，字符集utf8mb4，初始化脚本以deploy/mysql/init.sql为权威源。数据库账号遵循最小权限原则，应用服务使用受限账号appuser（仅SELECT/INSERT/UPDATE/DELETE），密码通过环境变量注入。共设计14张核心业务表，按职能分为四类：（1）用户与权限类：user表（含role字段驱动注解式鉴权，密码存Argon2id哈希）、employee表；（2）设备与监测类：gas、sensor、sensor_layout及明细表（外键级联删除）、monitor_point、patrol_car、environment_reading；（3）仿真与采样类：simulation_scenario、sensor_reading（通过source与quality_status字段标注数据来源与质量状态）、inspect_record；（4）预警与管理类：warning_history、emergency_plan。所有表含create_time与updated_at审计字段。"));

children.push(H2("3.3 关键算法"));
children.push(P("系统算法层以Python FastAPI服务独立承载，以“物理模型为锚、数据驱动为辅”为统一设计哲学。"));

children.push(PR([{ t: "3.3.1 物理信息神经网络代理的气体扩散仿真", b: true }], { noIndent: true }));
children.push(P("扩散仿真以经典高斯烟羽-烟团公式为物理基准，连续点源地面反射条件下的稳态质量浓度为："));
children.push(C("C(x,y,z) = Q / (2πu·σy·σz) · exp(-y²/2σy²) · [ exp(-(z-H)²/2σz²) + exp(-(z+H)²/2σz²) ]"));
children.push(P("其中Q为排放速率，u为有效输运风速，H为有效源高，σy、σz为Briggs扩散系数。运行时主力为条件化平流-扩散网格模型，建筑物硬阻挡区浓度强制归零保证不可穿透。为兼顾实时性与物理一致性，设计PINN代理（12→96→96→48→1小型MLP），核心创新为物理锚点-神经残差混合输出："));
children.push(C("C_final = max( 0.97·C_phys + 0.03·C_nn , 0 )"));
children.push(P("物理锚点权重0.97远大于神经权重0.03，确保神经网络仅做小幅残差修正，保证上风向浓度归零、浓度非负等物理不变量不被破坏，这对后续反演至关重要。模型经质量守恒、地面反射、稳定度单调性、非负衰减等四条物理不变量测试验证，以氨气为介质与CFD仿真对比结果趋势一致。"));

children.push(PR([{ t: "3.3.2 集合卡尔曼反演与改进粒子滤波的泄漏源溯源", b: true }], { noIndent: true }));
children.push(P("泄漏源反演为逆问题：已知多传感器观测y，反推源项θ=[x_s, y_s, logQ]。系统提供粗搜索、EKI精修、粒子滤波三通道，共用前向算子G（即扩散模型），保证正逆问题教师一致。EKI采用64集合成员迭代逼近后验，单步扰动观测更新为："));
children.push(C("θ_j^(n+1) = θ_j^n + C_θG·(C_GG + αΓ)^(-1)·( y + ξ_j − G(θ_j^n) )"));
children.push(P("改进粒子滤波采用12000粒子、36轮迭代，引入ESS触发重采样、Metropolis-Hastings重新采样与到达时间约束三重改进，输出95%可信区间。创新点在于：扩散与溯源共用前向算子G避免训练-推理不一致；EKI（快速点估计）与粒子滤波（后验分布）双通道互证，置信度有明确概率意义。"));

children.push(PR([{ t: "3.3.3 D* Lite动态逃生路径规划", b: true }], { noIndent: true }));
children.push(P("逃生路径规划采用D* Lite实现增量重规划，当起点或浓度场变化时仅局部修复路径，支持多出口批量规划。关键安全创新为高危区直接阻断而非降权："));
children.push(C("c(s,s') = +∞ , 当 max C ≥ C_block ；否则 c(s,s') = d(s,s')"));
children.push(P("浓度达阈值时通行代价置无穷大并移出图，确保高危区域绝不被算法穿过，符合应急疏散安全语义。"));

children.push(PR([{ t: "3.3.4 YOLO11m巡检图像人员识别", b: true }], { noIndent: true }));
children.push(P("人员识别基于Ultralytics YOLO11m，对巡检图像进行目标检测，仅保留类别person且置信度≥0.35的检测框，推理尺寸1024。接口返回统一响应外壳，含检测框、置信度、模型版本、requestId与运行耗时，识别记录入库。视频流连续识别为后续扩展。"));

children.push(H2("3.4 接口设计"));
children.push(P("系统对外接口遵循统一JSON响应协议{code, message, data, ok, timestamp, requestId}，requestId由过滤器在请求入口生成，经ThreadLocal+MDC贯穿后端与算法服务并写入日志，实现全链路追踪。接口按能力域分四类，统一前缀/api：（1）认证与用户管理：/api/auth/login、/api/auth/register、/api/user、/api/employee；（2）设备与监测：/api/sensor、/api/gas、/api/monitor-point、/api/car、/api/monitoring/overview等；（3）预警与应急：/api/history、/api/emergency-plan；（4）算法与图像识别：/api/analysis/person（YOLO识别）、/api/diffusion/simulate、/api/inversion/*、/api/planning/evacuation。算法服务通过X-API-Key鉴权，并提供/healthz存活探针与OpenAPI文档。"));

// 第四章
children.push(H1("第四章  测试报告"));
children.push(H2("4.1 测试流程"));
children.push(P("首先测试登录功能，输入账号（admin）与密码（123456），错误时给出提示；登录后点击“数字园区”验证三维地图缩放、漫游、视角切换等基本功能。进入智慧地图调整扩散参数，切换监控点位智能布局与出入口分布；点击扩散模拟生成实时浓度热力图，点击全建筑路径查看逃生规划结果（计算较耗算力，短暂卡顿属正常）；调整溯源参数后点击生成区域候选与精修骨架，观察二维地图上泄漏点位的收敛过程，若收敛点位偏差过大，多为泄漏气体类型与设备不匹配所致（如氨气储罐只能选择泄漏氨气），需重新调整参数。"));
children.push(P("接着测试小车巡检，在智巡监测页面点击手动预警，二维地图对应位置标红、气体状态置异常，进入小车详情页点击确认处理后异常重置并入库，可至首页或实时预警页查看新增历史记录。厂区图像巡检页面导入YOLO11m开源数据集图像素材后点击启动巡检，右侧正常识别并显示区域人数与位置即通过。人员管理模块测试按姓名、职位、状态的搜索及增删改查操作，数据同步更新即通过。"));

children.push(H2("4.2 主要测试"));
const testHead = ["测试模块", "测试用例", "预期结果", "测试结果"];
const testRows = [
  ["登录验证", "正确/错误账号密码", "正确登录/错误提示", "通过"],
  ["三维地图", "加载数字园区", "缩放漫游流畅", "通过"],
  ["扩散仿真", "设置参数启动扩散", "生成浓度热力图", "通过"],
  ["逃生路径", "全建筑路径", "出现逃生路线", "通过"],
  ["泄漏溯源", "生成候选+精修", "收敛至泄漏点位", "通过"],
  ["监控点位布局", "切换智能布局", "点位布局更新", "通过"],
  ["小车预警", "手动预警", "点位标红、气体异常", "通过"],
  ["小车处理", "确认处理", "状态重置、入库", "通过"],
  ["YOLO识别", "导入图像启动巡检", "识别人数与位置", "通过"],
  ["人员管理", "增删改查搜索", "数据同步更新", "通过"],
];
const tcolW = [1800, 2760, 2760, 2040];
children.push(new Table({
  borders: tableBorders,
  width: { size: 9360, type: WidthType.DXA },
  columnWidths: tcolW,
  rows: [
    new TableRow({ tableHeader: true, children: testHead.map((t, i) => cell(t, { head: true, w: tcolW[i] })) }),
    ...testRows.map(r => new TableRow({ children: r.map((t, i) => cell(t, { w: tcolW[i] })) }))
  ]
}));

children.push(H2("4.3 技术指标"));
const indHead = ["指标维度", "实现情况"];
const indRows = [
  ["安全性", "JWT+Argon2id密码哈希；注解式角色鉴权；最小权限appuser；算法服务X-API-Key鉴权；密钥环境变量注入不入代码；全链路requestId追踪"],
  ["扩展性", "前后端算法三层解耦；扩散/溯源/规划任务化路由；CFD、视频识别、真实硬件留扩展接口"],
  ["部署方便性", "Docker Compose一键编排；Nginx统一代理；.env配置密钥；支持生产域名部署"],
  ["可用性", "11页面完整，6核心业务页+404；统一错误处理；空数据合理展示"],
];
const icolW = [2000, 7360];
children.push(new Table({
  borders: tableBorders,
  width: { size: 9360, type: WidthType.DXA },
  columnWidths: icolW,
  rows: [
    new TableRow({ tableHeader: true, children: indHead.map((t, i) => cell(t, { head: true, w: icolW[i] })) }),
    ...indRows.map(r => new TableRow({ children: r.map((t, i) => cell(t, { w: icolW[i] })) }))
  ]
}));
children.push(P("经过各项功能测试，所有测试用例均通过验证，核心功能完整、算法运行稳定、界面交互流畅，满足化工园区智能安全管理的业务需求，系统可用性、稳定性与算法适配性均达到设计目标，具备工程实用价值。"));

// 第五章
children.push(H1("第五章  安装及使用"));
children.push(H2("5.1 系统环境要求"));
children.push(PR([{ t: "5.1.1 硬件环境：", b: true }, { t: "客户端/服务器：CPU 4核及以上，内存8GB及以上，硬盘空间50GB及以上，支持Windows 10/11操作系统；可选硬件：无人巡检小车、气体传感器、视频监控摄像头（用于真实场景部署）。" }], { noIndent: true }));
children.push(PR([{ t: "5.1.2 软件环境：", b: true }, { t: "开发/运行环境：JDK 21、IntelliJ IDEA、Visual Studio Code；数据库：MySQL 8.0、Navicat Premium；三维可视化平台：SuperMap iServer、SuperMap iPortal；前端环境：Node.js 18及以上、npm 8.x及以上、Vue 3.x、Vite 5.x；算法环境：Python 3.12、uv包管理器、Ultralytics YOLO11m及相关依赖。" }], { noIndent: true }));

children.push(H2("5.2 系统安装与访问"));
children.push(PR([{ t: "5.2.1 网址访问：", b: true }, { t: "直接访问网址 www.chemgas.lab6119.xyz 进行系统登录与访问。" }], { noIndent: true }));
children.push(PR([{ t: "5.2.2 本地部署：", b: true }], { noIndent: true }));
children.push(PR([{ t: "（1）三维数字大屏。", b: true }, { t: "SuperMap iServer：确保SuperMap iServer正常启动，在浏览器中访问http://localhost:8090/iserver进入iServer页面；在首页找到“服务管理”点击进入，点击快速发布，数据源选择文件型工作空间，将素材文件中化工厂三维场景的“化工厂4@化工厂.sxwu”上传发布，在服务管理中检测确保场景服务启动。SuperMap iPortal：打开iPortal安装路径，将素材文件中pic.zip压缩包解压至\\supermap-iportal-2025u1-windows-x64-all\\webapps路径下，之后启动iPortal；在浏览器中访问http://localhost:8190/iportal进入iPortal页面；在资源中心找到大屏点击进入，点击导入大屏，导入素材文件中exported-resources.zip；在我的大屏中打开导入的数字大屏，点击顶部中间预览按钮，复制预览页面网址；打开Vue3前端工程，将上一步复制的网址替换frontend/src/views/screen/index.vue中的SuperMap三维服务地址，完成园区三维场景服务访问路径配置。" }], { noIndent: true }));
children.push(PR([{ t: "（2）数据库。", b: true }, { t: "打开Navicat Premium，连接本地MySQL 8.0数据库，导入项目根目录deploy/mysql/init.sql初始化脚本，完成系统核心数据表的创建与基础数据初始化。" }], { noIndent: true }));
children.push(PR([{ t: "（3）前端。", b: true }, { t: "打开终端，进入前端项目根目录frontend/，执行npm install命令安装项目依赖；执行npm run dev命令启动前端开发服务，生成本地访问地址，通过Chrome/Edge浏览器打开访问。" }], { noIndent: true }));
children.push(PR([{ t: "（4）后端。", b: true }, { t: "用IntelliJ IDEA打开后端项目根目录backend/，加载pom.xml自动拉取并安装项目依赖；修改backend/src/main/resources/application.yml（或application-local.yml）配置文件，同步更新数据库连接、用户名、密码，并配置JWT_SECRET等环境变量；启动后端服务，确保前后端数据交互通畅。" }], { noIndent: true }));
children.push(PR([{ t: "（5）算法服务。", b: true }, { t: "用Visual Studio Code打开项目algorithm/目录，在仓库根目录执行uv sync安装算法核心依赖；若需启用YOLO11m人员识别，执行uv sync --extra yolo安装额外依赖。在仓库根目录执行uv run uvicorn algorithm.api_server:app --host 127.0.0.1 --port 8000启动扩散/溯源/规划算法服务，执行uv run uvicorn algorithm.polo:app --host 127.0.0.1 --port 8001启动YOLO11m目标检测服务，确保算法模块正常运行。" }], { noIndent: true }));
children.push(PR([{ t: "5.2.3 Docker一键部署（推荐）：", b: true }, { t: "系统提供Docker Compose一键编排，将Nginx、Java后端、Python算法服务、YOLO识别服务与MySQL数据库全部容器化。在deploy/目录下复制.env.example为.env并填入真实密钥（MYSQL_ROOT_PASSWORD、JWT_SECRET、ALGORITHM_API_KEY等），先构建前端静态产物（cd frontend && npm install && npm run build:pro），再执行docker compose --env-file .env up -d --build即可启动全栈服务，通过浏览器访问80端口进入系统。" }], { noIndent: true }));

children.push(H2("5.3 主要流程"));
children.push(P("启动顺序为：先启动数据库与三维大屏依赖（MySQL、SuperMap iServer/iPortal），再启动算法服务（algorithm/api_server.py占用8000端口、algorithm/polo.py占用8001端口），随后启动Java后端服务（backend/，占用8081端口），最后启动前端开发服务（frontend/，默认5173端口）。各服务启动成功后，通过浏览器访问前端地址进入系统页面（推荐使用Chrome浏览器）。生产环境可直接使用5.2.3的Docker一键部署，无需逐项手动启动。"));

// 第六章
children.push(H1("第六章  项目总结"));
children.push(P("本项目从中小型化工园区安全管控痛点出发，完成了集气体监测、泄漏预警、基于物理信息神经网络的扩散仿真与泄漏溯源、应急疏散、无人巡检、图像识别于一体的智能系统开发。团队按需求分析、架构设计、编码实现、系统测试标准流程推进，合理分解任务、分工协作，保障了项目进度与质量。开发期间克服了多源数据融合、扩散模型物理约束嵌入、溯源算法精度优化、前后端实时通信等难点：通过将气体扩散物理规律嵌入神经网络约束，采用物理锚点-神经残差混合机制，保证模型在上风向可识别性、浓度非负性等物理不变量上的稳定性；结合基于国标的传感器智能布局提升泄漏源定位准确性；优化D* Lite路径规划，对危险浓度区采用直接阻断而非降权，保障逃生路径安全语义。团队在编程、架构设计与问题排查能力上均获提升。"));
children.push(P("系统已实现预设核心功能，具备轻量化、低成本、易部署、易使用特点，可解决中小园区监测滞后、溯源不准、应急低效、巡检成本高等问题，具备较高实用价值与推广前景。未来可从三方面升级：一是优化扩散与溯源算法精度并扩充真实数据验证；二是扩展移动端、多园区联动与大数据分析；三是完善硬件适配与标准化接口，接入真实采集链路，加快产品化推广。"));

// 参考文献
children.push(H1("参考文献"));
const refs = [
  "[1] 万邦银, 蒯念生, 何雄元, 等. 免疫粒子群算法在修正高斯模型下的源强反演[J]. 中国安全科学学报, 2024, 34(7): 132-138.",
  "[2] RAISSI M, PERDIKARIS P, KARNIADAKIS G E. Physics-informed neural networks: a deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations[J]. Journal of Computational Physics, 2019, 378: 686-707.",
  "[3] JING Q, SONG X W, SUN B C, et al. Efficient estimation of natural gas leakage source terms using physical information and improved particle filtering[J]. Reliability Engineering & System Safety, 2025, 260: 113450.",
  "[4] 张建文, 卢世林, 冯磊磊. 基于复合形算法的危险气体泄漏溯源研究[J]. 中国安全科学学报, 2024, 34(10): 58-63.",
  "[5] KOENIG S, LIKHACHEV M. D* Lite[C]//Proceedings of the 18th National Conference on Artificial Intelligence. Menlo Park, CA: AAAI Press, 2002: 476-483.",
  "[6] HE Z C, SHEN K X, LAN M, et al. An evacuation path planning method for multi-hazard accidents in chemical industries based on risk perception[J]. Reliability Engineering & System Safety, 2024, 244: 109912.",
  "[7] KHAKZAD N. A methodology based on Dijkstra's algorithm and mathematical programming for optimal evacuation in process plants in the event of major tank fires[J]. Reliability Engineering & System Safety, 2023, 236: 109744.",
  "[8] 胡小兵, 袁莉燕, 李航, 等. 基于涟漪扩散算法的应急疏散路径优化方法研究[J]. 交通运输系统工程与信息, 2024, 24(1): 253-261.",
  "[9] 陈培珠, 陈国华, 门金坤. 化工园区应急响应阶段应急救援与疏散双向路径规划[J]. 化工进展, 2022, 41(1): 503-512.",
  "[10] MANE S, DHOTE R R, SINHA A, et al. Digital twin in the chemical industry: a review[J]. Digital Twins and Applications, 2024, 1(2): 118-130.",
  "[11] LIU Y, ZHANG M, ZHANG Y. Intelligent emergency assisted decision-making method based on standard digitalization: hazardous chemical accidents in industrial parks[J]. Journal of Safety Science and Resilience, 2024, 5(4): 475-486.",
  "[12] 中华人民共和国住房和城乡建设部, 国家市场监督管理总局. 石油化工可燃气体和有毒气体检测报警设计标准: GB/T 50493—2019[S]. 北京: 中国计划出版社, 2019.",
];
refs.forEach(t => children.push(new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  spacing: { line: 320, after: 40 },
  indent: { left: 420, hanging: 420 },
  children: [new TextRun({ text: t, font: FONT_BODY, size: SIZE_BODY })]
})));

// ============ 文档样式 ============
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT_BODY, size: SIZE_BODY } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: SIZE_H1, bold: true, font: FONT_H1 },
        paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 360, after: 240 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: SIZE_H2, bold: true, font: FONT_H2 },
        paragraph: { alignment: AlignmentType.LEFT, spacing: { before: 200, after: 120 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: SIZE_H3, bold: true, font: FONT_H3 },
        paragraph: { alignment: AlignmentType.LEFT, spacing: { before: 160, after: 80 }, outlineLevel: 2 } },
    ]
  },
  numbering: {
    config: [
      { reference: "layerList", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: "numList", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ]
  },
  sections: [{
    properties: {
      page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } }
    },
    children: children
  }]
});

Packer.toBuffer(doc).then(buf => {
  const out = "E:\\Migrated_From_C\\Users\\colorful\\Desktop\\localhost\\智孪安澜平台_项目书_折中版2.docx";
  fs.writeFileSync(out, buf);
  console.log("OK ->", out, "size:", buf.length);
});
