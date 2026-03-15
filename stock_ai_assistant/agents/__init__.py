"""
AI多智能体分析引擎 - 辩论增强版
基于TradingAgents-CN设计理念，实现多智能体实时辩论机制
"""

import json
import hashlib
import time
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import httpx

from stock_ai_assistant.config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    SILICONFLOW_API_KEY,
    CACHE_ENABLED,
    CACHE_EXPIRE,
)
from stock_ai_assistant.cache import CacheManager


@dataclass
class Message:
    """对话消息"""
    role: str
    content: str
    agent_name: str = ""
    timestamp: str = ""
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


@dataclass
class DebateRound:
    """辩论回合"""
    round_number: int
    speaker: str
    topic: str
    content: str
    reactions: List[Dict[str, str]] = field(default_factory=list)


class BaseAgent(ABC):
    """智能体基类"""
    
    def __init__(self, name: str, role: str, persona: str, expertise: str):
        self.name = name
        self.role = role
        self.persona = persona
        self.expertise = expertise
        self.messages: List[Message] = []
    
    @abstractmethod
    def analyze(self, stock_data: dict) -> str:
        """执行分析"""
        pass
    
    def react_to(self, statement: str, speaker: str) -> str:
        """对其他智能体的观点作出反应"""
        prompt = f"""你是{self.name}（{self.role}）。

当前讨论：{statement}
刚才发表观点的是：{speaker}

你的专业领域是：{self.expertise}
你的角色设定是：{self.persona}

请基于你的专业视角，对上述观点进行评论：
- 如果同意，说明原因并补充
- 如果不同意，提出你的不同看法
- 保持专业、客观

请用通俗易懂的语言回答。"""
        
        return self._call_llm(prompt)
    
    def _call_llm(self, prompt: str, model: str = "deepseek-chat") -> str:
        """调用LLM API"""
        api_key = SILICONFLOW_API_KEY or DEEPSEEK_API_KEY
        base_url = "https://api.siliconflow.cn/v1" if SILICONFLOW_API_KEY else DEEPSEEK_BASE_URL
        
        messages = [
            {"role": "system", "content": f"你是一位专业的{self.role}。请用专业但通俗易懂的语言回答。"},
            {"role": "user", "content": prompt}
        ]
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1500,
        }
        
        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    f"{base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
        except Exception as e:
            return f"API调用失败: {str(e)}"


class FundamentalAgent(BaseAgent):
    """基本面分析智能体"""
    
    def __init__(self):
        super().__init__(
            name="基本面分析师",
            role="资深财务分析师",
            persona="擅长公司基本面分析，关注盈利能力、成长性、估值水平",
            expertise="财务分析、估值模型、行业研究"
        )
    
    def analyze(self, stock_data: dict) -> str:
        prompt = f"""你是资深基本面分析师。请分析以下股票的基本面情况：

股票代码: {stock_data.get('stock_code', '')}
股票名称: {stock_data.get('stock_name', '')}
当前价格: ¥{stock_data.get('current_price', 0)}
所属行业: {stock_data.get('industry', '')}

请从以下几个维度进行分析：
1. 盈利能力评估（净利润、毛利率、ROE等）
2. 成长性分析（营收增长、利润增长）
3. 估值水平判断（市盈率、市净率）
4. 财务风险提示
5. 综合投资建议

请用通俗易懂的语言回答，适合散户投资者理解。保持专业但不要过于晦涩。"""
        
        result = self._call_llm(prompt)
        self.messages.append(Message(role="assistant", content=result, agent_name=self.name))
        return result


class TechnicalAgent(BaseAgent):
    """技术分析智能体"""
    
    def __init__(self):
        super().__init__(
            name="技术分析师",
            role="技术分析专家",
            persona="擅长K线形态、技术指标、趋势判断",
            expertise="K线分析、均线系统、MACD、RSI、趋势判断"
        )
    
    def analyze(self, stock_data: dict) -> str:
        prompt = f"""你是资深技术分析师。请分析以下股票的技术面情况：

股票代码: {stock_data.get('stock_code', '')}
股票名称: {stock_data.get('stock_name', '')}
当前价格: ¥{stock_data.get('current_price', 0)}

技术指标:
- MA5: {stock_data.get('ma5', 0)}
- MA10: {stock_data.get('ma10', 0)}
- MA20: {stock_data.get('ma20', 0)}
- MACD: {stock_data.get('macd', '')}
- RSI: {stock_data.get('rsi', 50)}

近期K线:
{stock_data.get('kline_data', '')}

请从以下几个维度进行分析：
1. 短期趋势判断
2. K线形态分析
3. 技术指标解读
4. 支撑位与压力位
5. 交易时机建议

请用通俗易懂的语言回答。"""
        
        result = self._call_llm(prompt)
        self.messages.append(Message(role="assistant", content=result, agent_name=self.name))
        return result


class SentimentAgent(BaseAgent):
    """市场情绪分析师"""
    
    def __init__(self):
        super().__init__(
            name="市场情绪分析师",
            role="行为金融学专家",
            persona="擅长分析市场情绪、资金流向、投资者行为",
            expertise="资金流向、换手率、市场情绪、游资动向"
        )
    
    def analyze(self, stock_data: dict) -> str:
        prompt = f"""你是市场情绪分析师。请分析以下股票的市场情绪：

股票代码: {stock_data.get('stock_code', '')}
股票名称: {stock_data.get('stock_name', '')}
涨跌幅: {stock_data.get('price_change', 0)}%
成交量: {stock_data.get('volume', 0)}

市场环境:
- 大盘走势: {stock_data.get('market_trend', '')}
- 行业表现: {stock_data.get('industry_performance', '')}
- 市场情绪: {stock_data.get('market_sentiment', '')}

请从以下几个维度进行分析：
1. 资金流向分析
2. 投资者情绪判断
3. 筹码分布分析
4. 短期情绪风险提示
5. 交易建议

请用通俗易懂的语言回答。"""
        
        result = self._call_llm(prompt)
        self.messages.append(Message(role="assistant", content=result, agent_name=self.name))
        return result


class RiskAgent(BaseAgent):
    """风险评估智能体"""
    
    def __init__(self):
        super().__init__(
            name="风控官",
            role="风险管理专家",
            persona="注重风险控制，擅长识别潜在风险",
            expertise="仓位管理、止损策略、风险评估、组合优化"
        )
    
    def analyze(self, stock_data: dict) -> str:
        prompt = f"""你是专业风险管理专家。请评估以下股票的投资风险：

股票代码: {stock_data.get('stock_code', '')}
股票名称: {stock_data.get('stock_name', '')}
当前价格: ¥{stock_data.get('current_price', 0)}
涨跌幅: {stock_data.get('price_change', 0)}%

风险因素:
- 波动率: {stock_data.get('volatility', '')}
- 换手率: {stock_data.get('turnover_rate', '')}

请从以下几个维度进行风险评估：
1. 市场风险
2. 行业风险
3. 个股风险
4. 仓位建议
5. 止损位建议

请用通俗易懂的语言回答。"""
        
        result = self._call_llm(prompt)
        self.messages.append(Message(role="assistant", content=result, agent_name=self.name))
        return result


class DebateManager:
    """辩论管理器 - 核心创新功能"""
    
    def __init__(self):
        self.fundamental_agent = FundamentalAgent()
        self.technical_agent = TechnicalAgent()
        self.sentiment_agent = SentimentAgent()
        self.risk_agent = RiskAgent()
        
        self.debate_history: List[DebateRound] = []
        self.max_rounds = 3
    
    def run_debate(self, stock_data: dict) -> Dict[str, Any]:
        """运行完整辩论流程"""
        
        debate_log = {
            "stages": [],
            "final_summary": "",
            "consensus": ""
        }
        
        stage1_result = self._stage1_initial_analysis(stock_data)
        debate_log["stages"].append({
            "stage": "第一轮：独立分析",
            "content": stage1_result,
            "participants": ["基本面分析师", "技术分析师", "情绪分析师", "风控官"]
        })
        
        stage2_result = self._stage2_critique(stage1_result)
        debate_log["stages"].append({
            "stage": "第二轮：交叉质询",
            "content": stage2_result,
            "type": "critique"
        })
        
        stage3_result = self._stage3_defense(stage1_result, stage2_result)
        debate_log["stages"].append({
            "stage": "第三轮：观点交锋",
            "content": stage3_result,
            "type": "debate"
        })
        
        final_result = self._stage4_consensus(stage1_result, stage2_result, stage3_result)
        debate_log["final_summary"] = final_result["summary"]
        debate_log["consensus"] = final_result["consensus"]
        debate_log["rating"] = final_result["rating"]
        debate_log["recommendation"] = final_result["recommendation"]
        
        return debate_log
    
    def _stage1_initial_analysis(self, stock_data: dict) -> Dict[str, str]:
        """第一阶段：各智能体独立分析"""
        results = {}
        
        results["基本面分析"] = self.fundamental_agent.analyze(stock_data)
        results["技术分析"] = self.technical_agent.analyze(stock_data)
        results["情绪分析"] = self.sentiment_agent.analyze(stock_data)
        results["风险评估"] = self.risk_agent.analyze(stock_data)
        
        return results
    
    def _stage2_critique(self, stage1_results: Dict[str, str]) -> Dict[str, str]:
        """第二阶段：交叉质询 - 每个智能体对其他观点进行评论"""
        critiques = {}
        
        tech_critique = self.risk_agent.react_to(
            stage1_results["技术分析"],
            "技术分析师"
        )
        critiques["风控官对技术分析的评价"] = tech_critique
        
        fund_critique = self.technical_agent.react_to(
            stage1_results["基本面分析"],
            "基本面分析师"
        )
        critiques["技术分析师对基本面分析的评价"] = fund_critique
        
        risk_critique = self.sentiment_agent.react_to(
            stage1_results["风险评估"],
            "风控官"
        )
        critiques["情绪分析师对风控观点的评价"] = risk_critique
        
        return critiques
    
    def _stage3_defense(self, stage1: Dict[str, str], stage2: Dict[str, str]) -> Dict[str, str]:
        """第三阶段：观点交锋 - 智能体回应质疑"""
        debates = {}
        
        tech_response = self.technical_agent.react_to(
            stage2["风控官对技术分析的评价"],
            "风控官"
        )
        debates["技术分析师的回应"] = tech_response
        
        fund_response = self.fundamental_agent.react_to(
            stage2["技术分析师对基本面分析的评价"],
            "技术分析师"
        )
        debates["基本面分析师的回应"] = fund_response
        
        return debates
    
    def _stage4_consensus(self, stage1: Dict, stage2: Dict, stage3: Dict) -> Dict[str, str]:
        """第四阶段：达成共识 - 决策官综合所有观点"""
        
        synthesis_prompt = f"""作为投资决策委员会主席，你需要综合多方专家的分析和辩论，给出最终投资建议。

【第一轮：专家分析】
基本面分析：
{stage1.get('基本面分析', '')}

技术分析：
{stage1.get('技术分析', '')}

情绪分析：
{stage1.get('情绪分析', '')}

风险评估：
{stage1.get('风险评估', '')}

【第二轮：交叉质询】
{stage2.get('风控官对技术分析的评价', '')}

{stage2.get('技术分析师对基本面分析的评价', '')}

【第三轮：观点交锋】
{stage3.get('技术分析师的回应', '')}

{stage3.get('基本面分析师的回应', '')}

请综合以上所有分析、质询和回应，给出：
1. 综合投资评级（★★★★★强烈推荐/★★★★☆推荐/★★★☆☆中性/★★☆☆☆不建议）
2. 简明扼要的投资建议
3. 建议仓位（轻仓/半仓/重仓）
4. 止损位
5. 持有期限

注意：
- 综合考虑各方观点，包括质疑和反驳
- 权衡机会与风险
- 用通俗易懂的语言，适合散户理解"""

        api_key = SILICONFLOW_API_KEY or DEEPSEEK_API_KEY
        base_url = "https://api.siliconflow.cn/v1" if SILICONFLOW_API_KEY else DEEPSEEK_BASE_URL
        
        messages = [
            {"role": "system", "content": "你是一位经验丰富的投资决策专家，擅长综合各方信息做出最佳投资决策。"},
            {"role": "user", "content": synthesis_prompt}
        ]
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": messages,
            "temperature": 0.5,
            "max_tokens": 2000,
        }
        
        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    f"{base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                final_text = result["choices"][0]["message"]["content"]
        except Exception as e:
            final_text = f"决策生成失败: {str(e)}"
        
        rating = "★★★☆☆"
        recommendation = "建议观望"
        
        if "强烈推荐" in final_text:
            rating = "★★★★★"
            recommendation = "强烈推荐买入"
        elif "推荐" in final_text:
            rating = "★★★★☆"
            recommendation = "建议买入"
        elif "中性" in final_text:
            rating = "★★★☆☆"
            recommendation = "建议观望"
        else:
            rating = "★★☆☆☆"
            recommendation = "不建议买入"
        
        return {
            "summary": final_text,
            "consensus": "经辩论后达成共识",
            "rating": rating,
            "recommendation": recommendation
        }


class AIAnalysisEngine:
    """AI分析引擎 - 整合辩论机制"""
    
    def __init__(self):
        self.cache = CacheManager() if CACHE_ENABLED else None
        self.debate_manager = DebateManager()
    
    def analyze(self, stock_code: str, stock_data: dict, use_cache: bool = True) -> dict:
        """执行完整的AI辩论分析"""
        
        cache_key = f"debate_analysis_{stock_code}_{hashlib.md5(str(stock_data).encode()).hexdigest()[:8]}"
        
        if use_cache and self.cache:
            cached_result = self.cache.get(cache_key)
            if cached_result:
                return cached_result
        
        debate_result = self.debate_manager.run_debate(stock_data)
        
        full_result = {
            "stock_code": stock_code,
            "stock_name": stock_data.get("stock_name", ""),
            "current_price": stock_data.get("current_price", 0),
            "price_change": stock_data.get("price_change", 0),
            "timestamp": datetime.now().isoformat(),
            "debate": debate_result,
            "summary": {
                "rating": debate_result.get("rating", "★★★☆☆"),
                "recommendation": debate_result.get("recommendation", "建议观望"),
                "highlights": debate_result.get("final_summary", "")[:300]
            }
        }
        
        if self.cache:
            self.cache.set(cache_key, full_result, CACHE_EXPIRE["llm_analysis"])
        
        return full_result
    
    def quick_analyze(self, stock_code: str, stock_data: dict) -> dict:
        """快速分析（无辩论）"""
        from stock_ai_assistant.agents import AIAnalysisEngine as SimpleEngine
        
        simple_engine = SimpleEngine()
        return simple_engine.analyze(stock_code, stock_data)
