\# Nexent\_Agent\_pra



\## FitLife 健康生活规划多智能体系统



本项目基于 Nexent 平台开发，实现了一个面向日常健康生活管理的多智能体系统。系统能够根据用户的身高、体重、所在城市、饮食习惯、运动基础和时间安排，生成一周健康生活计划。



\## 功能特点



\- 多智能体协作：主智能体协调饮食规划、运动规划、采购清单、执行监督和调整建议智能体。

\- BMI 计算：通过本地 MCP 工具计算用户 BMI，并给出基础建议。

\- 天气运动建议：根据城市天气判断是否适合户外运动。

\- 购物清单 CSV 生成：根据采购清单生成 `fitlife\_shopping\_list.csv` 文件。

\- 执行反馈调整：根据用户反馈调整后续计划，降低执行难度。



\## 智能体结构



```text

健康生活规划助手（主智能体）

├── 饮食规划智能体

├── 运动规划智能体

├── 采购清单智能体

├── 执行监督智能体

├── 调整建议智能体

└── FitLifeMCP 工具服务

&#x20;   ├── calculate\_bmi

&#x20;   ├── get\_weather\_exercise\_advice

&#x20;   └── generate\_shopping\_csv

MCP 服务运行方式



进入 MCP 服务目录后运行：



pip install mcp requests

python server.py



Nexent 中 MCP 服务地址配置为：



http://host.docker.internal:8000/sse

仓库文件说明

* server.py                     FitLifeMCP 工具服务代码
* fitlife\_agent\_export.json      Nexent 智能体导出 JSON
* fitlife\_shopping\_list.csv      示例购物清单 CSV
* README.md                      项目说明

示例输入

我身高165cm，体重56kg，在重庆，平时运动较少，晚上有40分钟时间。

这周想开始健康生活，主要想控制饮食、增加一点运动。

早上时间很少，中午一般在食堂吃，晚上可以简单做饭。

请先计算BMI，再结合重庆天气判断今晚是否适合户外跑步，

然后帮我安排一周饮食、运动、采购清单，并生成购物清单CSV。

项目总结



本项目实现了“基础指标计算—天气判断—饮食规划—运动规划—采购准备—执行监督—反馈调整”的完整闭环。相比单一问答式智能体，本项目结合了 Nexent 多智能体协作和 MCP 工具调用，具有更强的实际应用价值。

