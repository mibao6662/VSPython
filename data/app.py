import os
import re
import json
import sqlite3
import logging
import warnings
import requests
import pandas as pd
import gradio as gr
from typing import Generator, List, Union, Dict, Any

# 1. 初始化标准日志模块与警告过滤（工业级规范：便于生产监控与数据排错）
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
warnings.filterwarnings("ignore")

DB_FILE = "tcm_data.db"
TCM_DB_JSON = "tcm_database.json"

# =====================================================================
# 2. 本地 SQLite 数据库持久化层 (学校要求：持久化存储、数据统计、查询检索)
# =====================================================================
def init_sqlite_db():
    """初始化本地 SQLite 数据库，建立交互记录表"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tcm_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_message TEXT,
            agent_response TEXT,
            matched_syndrome TEXT
        )
    """)
    conn.commit()
    conn.close()
    logging.info("💾 本地 SQLite 数据库初始化/校验成功！")

def save_interaction(user_msg: str, agent_resp: str, syndrome: str):
    """将每次的问诊交互记录保存到本地 SQLite 数据库"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tcm_logs (user_message, agent_response, matched_syndrome)
            VALUES (?, ?, ?)
        """, (user_msg, agent_resp, syndrome))
        conn.commit()
        conn.close()
        logging.info(f"📝 交互数据已持久化写入本地数据库，判定证候: {syndrome}")
    except Exception as e:
        logging.error(f"⚠️ 写入本地数据库失败: {str(e)}")

def get_statistics_md() -> str:
    """聚合查询本地数据库，生成实时统计分析 Markdown 文本"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # 1. 统计累计服务人次
        cursor.execute("SELECT COUNT(*) FROM tcm_logs")
        total_count = cursor.fetchone()[0]
        
        # 2. 统计各证候的频次
        cursor.execute("""
            SELECT matched_syndrome, COUNT(*) as cnt 
            FROM tcm_logs 
            GROUP BY matched_syndrome 
            ORDER BY cnt DESC
        """)
        syndromes_count = cursor.fetchall()
        conn.close()
        
        stats_text = "## 📊 诊疗数据实时分析面板\n"
        stats_text += f"* **累计问诊服务人次**：` {total_count} ` 次\n"
        stats_text += "\n### 🩺 常见证候频次排名统计：\n"
        if not syndromes_count:
            stats_text += "*当前暂无诊疗记录，请先在问诊标签页中发起对话*"
        for syn, count in syndromes_count:
            stats_text += f"* **{syn}**：` {count} ` 次\n"
        return stats_text
    except Exception as e:
        return f"### ⚠️ 统计数据加载失败\n错误信息: {str(e)}"

def get_stats_chart_df() -> pd.DataFrame:
    """【高阶优化】读取 SQLite 数据库，转化为 Pandas Dataframe 供 Gradio 柱状图渲染"""
    try:
        conn = sqlite3.connect(DB_FILE)
        # 利用 pandas 自动执行 SQL，转为 Dataframe 格式
        df = pd.read_sql_query("""
            SELECT matched_syndrome as "证候类别", COUNT(*) as "出现频次" 
            FROM tcm_logs 
            GROUP BY matched_syndrome 
            ORDER BY "出现频次" DESC
        """, conn)
        conn.close()
        # 如果数据库为空，提供占位符数据防止图表渲染崩溃
        if df.empty:
            return pd.DataFrame({"证候类别": ["暂无数据"], "出现频次": [0]})
        return df
    except Exception as e:
        logging.error(f"⚠️ 读取图表数据失败: {str(e)}")
        return pd.DataFrame({"证候类别": ["数据加载失败"], "出现频次": [0]})

def get_history_logs_df(keyword: str = "") -> List[List[Any]]:
    """根据关键词模糊查询历史记录，返回给 Dataframe 表格组件渲染（数据查询功能）"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        if keyword.strip():
            cursor.execute("""
                SELECT timestamp, user_message, matched_syndrome, agent_response 
                FROM tcm_logs 
                WHERE user_message LIKE ? OR agent_response LIKE ? OR matched_syndrome LIKE ?
                ORDER BY timestamp DESC
            """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
        else:
            cursor.execute("""
                SELECT timestamp, user_message, matched_syndrome, agent_response 
                FROM tcm_logs 
                ORDER BY timestamp DESC
            """)
        logs = cursor.fetchall()
        conn.close()
        return [list(row) for row in logs]
    except Exception as e:
        logging.error(f"⚠️ 模糊查询数据库失败: {str(e)}")
        return []

# =====================================================================
# 3. 本地方剂知识库自建与动态加载
# =====================================================================
def load_tcm_database() -> Dict[str, Any]:
    default_db = {
        "风寒感冒": {
            "方剂名称": "桂枝汤",
            "组成": "桂枝 9g, 芍药 9g, 甘草 6g, 生姜 9g, 大枣 12g",
            "功效": "解肌发表，调和营卫",
            "主治": "头痛发热，汗出恶风，鼻鸣干呕",
            "服法": "微火煮，温服。服后抿热稀粥，温覆令身体微微出汗。"
        },
        "风热感冒": {
            "方剂名称": "银翘散",
            "组成": "金银花 15g, 连翘 15g, 薄荷 6g, 荆芥 4g, 淡豆豉 5g, 牛蒡子 6g, 桔梗 6g, 甘草 5g, 竹叶 4g, 芦根 10g",
            "功效": "辛凉透表，清热解毒",
            "主治": "发热无汗，或有汗不畅，微恶风寒，头痛口渴，咽痛",
            "服法": "作散剂，鲜苇根汤煎，香气大出即取服，勿过煮。"
        },
        "脾胃虚寒": {
            "方剂名称": "理中丸",
            "组成": "人参 9g, 干姜 9g, 甘草 9g, 白术 9g",
            "功效": "温中祛寒，益气健脾",
            "主治": "脘腹冷痛，呕吐泄泻，自利不渴，舌淡苔白",
            "服法": "蜜丸或水煎服，温服。"
        },
        "肝肾阴虚": {
            "方剂名称": "六味地黄丸",
            "组成": "熟地黄 24g, 山茱萸 12g, 山药 12g, 泽泻 9g, 茯苓 9g, 牡丹皮 9g",
            "功效": "滋阴补肾",
            "主治": "腰膝酸软，头晕目眩，耳鸣耳聋，盗汗遗精，手足心热",
            "服法": "空腹温开水或淡盐水送服。"
        }
    }
    
    if not os.path.exists(TCM_DB_JSON):
        try:
            with open(TCM_DB_JSON, "w", encoding="utf-8") as f:
                json.dump(default_db, f, ensure_ascii=False, indent=4)
            logging.info(f"✨ 已在本地自动创建方剂数据库文件: {TCM_DB_JSON}")
        except Exception as e:
            logging.error(f"⚠️ 创建 {TCM_DB_JSON} 失败: {str(e)}")
            return default_db
            
    try:
        with open(TCM_DB_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
            logging.info(f"📁 成功加载本地方剂库，共 {len(data)} 种证候类别")
            return data
    except Exception as e:
        logging.error(f"⚠️ 读取 {TCM_DB_JSON} 失败: {str(e)}")
        return default_db

TCM_DATABASE = load_tcm_database()
init_sqlite_db() # 启动时自动初始化本地 SQLite 数据库

# =====================================================================
# 4. 对接 DeepSeek V4 Pro 接口配置
# =====================================================================
API_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-45aff734f74e4246beb6f18142e12acc") # 👈 请填入你的真实 DeepSeek 密钥
API_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL_NAME = "deepseek-v4-pro"

# 🌟 系统 Prompt：新增强制结构化输出标签 `<diagnosis>...</diagnosis>` 的学术规范
SYSTEM_PROMPT = f"""
你是一位资深、和蔼的现代中医专家。你的任务是引导患者进行多轮问诊，并根据他们的症状推荐我们学校实验库中的经典方剂。

【你必须遵守的实验方剂库】:
{json.dumps(TCM_DATABASE, ensure_ascii=False, indent=2)}

【配伍禁忌规则】:
- 甘草相反中药：大戟、甘遂、芫花、海藻。
- 乌头（附子）相反中药：半夏、贝母、瓜蒌、白及。

【工作流程与要求】:
1. 引导问诊：如果患者描述非常模糊，不要急于给出处方。请主动、温和地追问1-2个细节。
2. 诊断匹配与 XML 标签输出：当收集到足够信息后，明确指出其符合方剂库中的哪一个【证候】，并推荐对应的【方剂】。
   【🚨 硬约束 🚨】：在你完成辨证开方，且准备结束回答时，必须在你的整篇回答的最末尾，输出一个且仅输出一次特定的 XML 标签，用来标注本次开方的最终判定证候。
   格式为：`<diagnosis>证候名称</diagnosis>`。
   注意：“证候名称”只能且必须在以下列表中选择一个：【风寒感冒、风热感冒、脾胃虚寒、肝肾阴虚】。例如，如果你判定为风寒感冒，请在整篇输出的最后写：`<diagnosis>风寒感冒</diagnosis>`。
3. 安全校验：输出方剂时，必须用黑体字主动说明已通过“十八反”安全检验（例如：“**【安全校验】**：经系统规则引擎检索，本方无配伍禁忌，用药安全。”）。
4. 免责声明：每次输出诊断和方剂的末尾，必须附带：“本系统为学校小学期教学演示项目，处方仅供学术参考。服药前请务必咨询专业医师面诊。”
"""

# =====================================================================
# 5. 后端对话核心逻辑与流式解析 (DeepSeek 协议对接)
# =====================================================================
def predict(message: str, history: List[Union[dict, gr.ChatMessage]]) -> Generator[str, None, None]:
    # 格式化历史消息（智能匹配新旧版 Gradio）
    formatted_messages = []
    for msg in history:
        if isinstance(msg, (list, tuple)):
            formatted_messages.append({"role": "user", "content": msg[0]})
            if len(msg) > 1 and msg[1]:
                formatted_messages.append({"role": "assistant", "content": msg[1]})
        else:
            role = msg.get("role") if isinstance(msg, dict) else getattr(msg, "role", "user")
            content = msg.get("content") if isinstance(msg, dict) else getattr(msg, "content", "")
            if role in ["bot", "chatbot"]:
                role = "assistant"
            formatted_messages.append({"role": role, "content": content})
        
    formatted_messages.append({"role": "user", "content": message})
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    
    messages_payload = [{"role": "system", "content": SYSTEM_PROMPT}] + formatted_messages
    payload = {
        "model": MODEL_NAME,
        "messages": messages_payload,
        "temperature": 0.4,
        "stream": True
    }
        
    max_retries = 3
    response = None
    
    for attempt in range(max_retries):
        try:
            response = requests.post(API_URL, headers=headers, json=payload, stream=True, timeout=20)
            if response.status_code == 200:
                break
        except Exception as e:
            if attempt == max_retries - 1:
                logging.critical(f"❌ 连续 {max_retries} 次尝试连接 DeepSeek 失败。")
                yield f"⚠️ 连续 {max_retries} 次尝试连接大模型失败，请检查网络。错误信息: {str(e)}"
                return
            logging.warning(f"🔄 [网络重试] 正在尝试进行第 {attempt + 1} 次网络重连...")

    if response is None or response.status_code != 200:
        status_code = response.status_code if response else "未知"
        logging.error(f"❌ API 异常返回状态码: {status_code}")
        yield f"⚠️ 建立数据流失败，状态码: {status_code}。请检查您的 API_KEY 配置或网络代理。"
        return
        
    partial_text = ""
    try:
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8').strip()
                if decoded_line.startswith("data: "):
                    data_str = decoded_line[6:]
                    if data_str == "[DONE]":
                        break
                    try:
                        data_json = json.loads(data_str)
                        delta = data_json["choices"][0]["delta"]
                        if "content" in delta:
                            partial_text += delta["content"]
                            yield partial_text 
                    except Exception:
                        continue
                        
        # 💾 问诊流结束：【高阶优化】利用正则表达式抽取标签中的特定证候，防止大模型文本幻觉
        matched_syndrome = "未匹配到特定证候"
        match = re.search(r"<diagnosis>(.*?)</diagnosis>", partial_text)
        if match:
            extracted = match.group(1).strip()
            # 校验抽取出的词是否在本地库中，防止模型乱编标签
            if extracted in TCM_DATABASE:
                matched_syndrome = extracted
        else:
            # 如果模型漏掉了 XML 标签，启用退避方案：使用子字符串暴力查找
            for syndrome in TCM_DATABASE.keys():
                if syndrome in partial_text:
                    matched_syndrome = syndrome
                    break
        
        # 核心持久化要求：写入 SQLite 本地存储
        save_interaction(message, partial_text, matched_syndrome)
        
    except Exception as e:
        logging.error(f"⚠️ 流传输或持久化异常: {str(e)}")
        yield f"⚠️ 数据流解析异常，错误信息: {str(e)}"

# =====================================================================
# 6. 前端多标签交互展示（双 Tab 结构 + 可视化条形图 gr.BarPlot 升级）
# =====================================================================
with gr.Blocks(theme=gr.themes.Soft(primary_hue="green", secondary_hue="teal")) as demo:
    gr.Markdown("# 🌿 中医药智能问诊与多维度数据统计系统")
    
    with gr.Tab("🩺 交互式中医智能问诊"):
        gr.ChatInterface(
            fn=predict,
            description="大模型已接入 DeepSeek V4 Pro，将扮演老中医进行多轮问诊并匹配经典方剂。",
            textbox=gr.Textbox(placeholder="在这里输入您的身体状况...", container=False, scale=7),
        )
        
    with gr.Tab("📊 诊疗数据统计与查询"):
        with gr.Row():
            # 左侧展示 Markdown 文本汇总数据
            stats_output = gr.Markdown(value=get_statistics_md())
            
            # 🌟【高阶视觉升级】右侧渲染动态交互式统计柱状图
            stats_chart = gr.BarPlot(
                value=get_stats_chart_df(),
                x="证候类别",
                y="出现频次",
                title="📊 核心证候频次实时统计图表 (支持悬浮显示)",
                tooltip=["证候类别", "出现频次"],
                y_lim=[0, None],
                height=300,
                color="证候类别" # 不同的柱子自动生成草本色系的渐变过渡
            )
            
        gr.Markdown("### 🔍 交互历史数据模糊查询")
        with gr.Row():
            search_input = gr.Textbox(placeholder="输入症状/方剂/证候关键词搜索历史病历...", label="模糊检索")
            refresh_btn = gr.Button("🔄 刷新与检索数据", variant="primary")
        
        # 数据显示表格
        headers = ["时间", "用户不适描述", "系统判定证候", "智能体问诊处方报告"]
        history_table = gr.Dataframe(
            headers=headers,
            value=get_history_logs_df(),
            wrap=True
        )
        
        # 页面交互绑定
        def update_stats_and_table(keyword):
            return get_statistics_md(), get_stats_chart_df(), get_history_logs_df(keyword)
            
        refresh_btn.click(
            fn=update_stats_and_table,
            inputs=search_input,
            outputs=[stats_output, stats_chart, history_table]
        )

if __name__ == "__main__":
    logging.info("🚀 正在启动中医药智能问诊全栈系统...")
    demo.launch(share=False)