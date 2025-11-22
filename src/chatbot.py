from neo4j import GraphDatabase
import re

# 使用您的计算巢连接信息
URI = "bolt://121.40.57.28:7687"
AUTH = ("admin", "!RIhbKn75pOohc3Wy")
GRAPH_NAME = "default"

class DiseaseChatBot:
    def __init__(self):
        self.driver = GraphDatabase.driver(URI, auth=AUTH)
        print("疾病知识图谱智能问答系统")
        print("=" * 50)
        
    def close(self):
        self.driver.close()
    
    def execute_cypher(self, cypher, params=None):
        """执行Cypher查询"""
        with self.driver.session(database=GRAPH_NAME) as session:
            try:
                result = session.run(cypher, params or {})
                return list(result)
            except Exception as e:
                print(f"查询错误: {e}")
                return None
    
    def parse_query(self, user_input):
        """解析用户输入并返回相应回答"""
        user_input = user_input.strip().lower()
        
        # 所有疾病查询
        if re.search(r'所有疾病|疾病列表|查看疾病', user_input):
            return self.query_all_diseases()
        
        # 症状查询
        if re.search(r'症状', user_input):
            disease_name = self.extract_disease_name(user_input)
            if disease_name:
                return self.query_disease_symptom(disease_name)
        
        # 治疗查询
        if re.search(r'治疗|怎么治|怎么办', user_input):
            disease_name = self.extract_disease_name(user_input)
            if disease_name:
                return self.query_disease_treatment(disease_name)
        
        # 并发症查询
        if re.search(r'并发症|引发|导致', user_input):
            disease_name = self.extract_disease_name(user_input)
            if disease_name:
                return self.query_disease_complication(disease_name)
        
        # 药物查询
        if re.search(r'药物|用药|什么药', user_input):
            disease_name = self.extract_disease_name(user_input)
            if disease_name:
                return self.query_disease_drug(disease_name)
        
        # 科室查询
        if re.search(r'科室|哪个科|看什么科', user_input):
            disease_name = self.extract_disease_name(user_input)
            if disease_name:
                return self.query_disease_department(disease_name)
        
        # 简单疾病查询
        disease_name = self.extract_disease_name(user_input)
        if disease_name:
            return self.query_disease_info(disease_name)
        
        # 统计查询
        if re.search(r'多少种|总数|统计', user_input):
            return self.query_disease_count()
        
        # 关系查询
        if re.search(r'关系|关联|相关', user_input):
            return self.query_all_relationships()
        
        return self.get_help_message()
    
    def extract_disease_name(self, user_input):
        """从用户输入中提取疾病名称"""
        diseases = ['糖尿病', '高血压', '癫痫', '乙肝', '阳痿', '月经不调', '颈椎病']
        for disease in diseases:
            if disease in user_input:
                return disease
        return None
    
    def query_all_diseases(self):
        """查询所有疾病"""
        cypher = "MATCH (n:Disease) RETURN n.name, n.department, n.part ORDER BY n.name"
        result = self.execute_cypher(cypher)
        
        if result:
            response = "所有疾病信息：\n"
            for record in result:
                response += f"• {record['n.name']} - 科室: {record['n.department']} - 部位: {record['n.part']}\n"
            return response
        return "未找到疾病信息"
    
    def query_disease_info(self, disease_name):
        """查询疾病详细信息"""
        cypher = "MATCH (n:Disease {name: $name}) RETURN n"
        result = self.execute_cypher(cypher, {"name": disease_name})
        
        if result and len(result) > 0:
            disease = result[0]['n']
            response = f"{disease_name}的详细信息：\n"
            response += f"  别名：{disease.get('alias', '无')}\n"
            response += f"  发病部位：{disease.get('part', '无')}\n"
            response += f"  易感人群：{disease.get('age', '无')}\n"
            response += f"  传染性：{disease.get('infection', '无')}\n"
            response += f"  医保：{disease.get('insurance', '无')}\n"
            response += f"  就诊科室：{disease.get('department', '无')}\n"
            response += f"  症状：{disease.get('symptom', '无')}\n"
            response += f"  并发症：{disease.get('complication', '无')}\n"
            response += f"  治疗方法：{disease.get('treatment', '无')}\n"
            response += f"  常用药物：{disease.get('drug', '无')}\n"
            response += f"  治疗周期：{disease.get('period', '无')}\n"
            response += f"  治愈率：{disease.get('rate', '无')}\n"
            response += f"  治疗费用：{disease.get('money', '无')}\n"
            return response
        return f"未找到{disease_name}的信息"
    
    def query_disease_symptom(self, disease_name):
        """查询疾病症状"""
        cypher = "MATCH (n:Disease {name: $name}) RETURN n.symptom"
        result = self.execute_cypher(cypher, {"name": disease_name})
        
        if result and len(result) > 0:
            symptom = result[0]['n.symptom']
            if symptom and symptom != '无':
                return f"{disease_name}的主要症状：{symptom}"
            return f"{disease_name}的症状信息暂无"
        return f"未找到{disease_name}的症状信息"
    
    def query_disease_treatment(self, disease_name):
        """查询治疗方法"""
        cypher = "MATCH (n:Disease {name: $name}) RETURN n.treatment, n.period"
        result = self.execute_cypher(cypher, {"name": disease_name})
        
        if result and len(result) > 0:
            treatment = result[0]['n.treatment']
            period = result[0]['n.period']
            response = f"{disease_name}的治疗方法：{treatment if treatment and treatment != '无' else '暂无信息'}"
            if period and period != '无':
                response += f"\n治疗周期：{period}"
            return response
        return f"未找到{disease_name}的治疗信息"
    
    def query_disease_complication(self, disease_name):
        """查询并发症"""
        # 先查询并发症关系
        cypher = """
        MATCH (a:Disease {name: $name})-[r:HAS_COMPLICATION]->(b:Disease)
        RETURN b.name, r.relation
        """
        result = self.execute_cypher(cypher, {"name": disease_name})
        
        if result and len(result) > 0:
            response = f"{disease_name}可能引发的并发症：\n"
            for record in result:
                response += f"• {record['b.name']} ({record['r.relation']})\n"
            return response
        
        # 如果没有并发症关系，查询疾病本身的并发症字段
        cypher = "MATCH (n:Disease {name: $name}) RETURN n.complication"
        result = self.execute_cypher(cypher, {"name": disease_name})
        if result and len(result) > 0:
            complication = result[0]['n.complication']
            if complication and complication != '无':
                return f"{disease_name}的并发症：{complication}"
            return f"{disease_name}的并发症信息暂无"
        return f"未找到{disease_name}的并发症信息"
    
    def query_disease_drug(self, disease_name):
        """查询药物信息"""
        cypher = "MATCH (n:Disease {name: $name}) RETURN n.drug"
        result = self.execute_cypher(cypher, {"name": disease_name})
        
        if result and len(result) > 0:
            drug = result[0]['n.drug']
            if drug and drug != '无':
                return f"{disease_name}的常用药物：{drug}"
            return f"{disease_name}的药物信息暂无"
        return f"未找到{disease_name}的药物信息"
    
    def query_disease_department(self, disease_name):
        """查询就诊科室"""
        cypher = "MATCH (n:Disease {name: $name}) RETURN n.department"
        result = self.execute_cypher(cypher, {"name": disease_name})
        
        if result and len(result) > 0:
            department = result[0]['n.department']
            if department and department != '无':
                return f"{disease_name}应该就诊的科室：{department}"
            return f"{disease_name}的科室信息暂无"
        return f"未找到{disease_name}的科室信息"
    
    def query_disease_count(self):
        """查询疾病数量"""
        cypher = "MATCH (n:Disease) RETURN count(n) as count"
        result = self.execute_cypher(cypher)
        
        if result and len(result) > 0:
            count = result[0]['count']
            return f"知识库中共有{count}种疾病信息"
        return "未找到疾病数据"
    
    def query_all_relationships(self):
        """查询所有关系"""
        cypher = """
        MATCH (a:Disease)-[r]->(b:Disease) 
        RETURN a.name, type(r), b.name, r.relation
        ORDER BY a.name
        """
        result = self.execute_cypher(cypher)
        
        if result and len(result) > 0:
            response = "疾病关系列表：\n"
            for record in result:
                rel_type = "并发症" if "COMPLICATION" in record['type(r)'] else "相关疾病"
                response += f"• {record['a.name']} --{rel_type}-> {record['b.name']} ({record['r.relation']})\n"
            return response
        return "未找到疾病关系信息"
    
    def get_help_message(self):
        """获取帮助信息"""
        return """我可以回答以下类型的疾病问题：

1. 查询疾病信息：
   - "糖尿病"（查询详细信息）
   - "所有疾病"（查看疾病列表）

2. 症状和治疗：
   - "糖尿病的症状"
   - "癫痫怎么治疗"

3. 并发症和关系：
   - "乙肝的并发症" 
   - "疾病关系"（查看所有关系）

4. 药物和科室：
   - "高血压用什么药"
   - "糖尿病看哪个科"

5. 统计信息：
   - "有多少种疾病"

请告诉我您想了解什么疾病信息？"""
    
    def run(self):
        """运行对话系统"""
        print("欢迎使用疾病知识图谱问答系统！")
        print("输入'退出'或'quit'结束对话")
        print("输入'帮助'查看支持的问题类型\n")
        
        while True:
            try:
                user_input = input("您想问什么疾病问题？: ").strip()
                
                if user_input.lower() in ['退出', 'quit', 'exit']:
                    print("感谢使用，再见！")
                    break
                    
                if user_input.lower() in ['帮助', 'help']:
                    print(self.get_help_message())
                    continue
                    
                if not user_input:
                    continue
                    
                response = self.parse_query(user_input)
                print(f"\n{response}\n")
                print("=" * 60)
                
            except KeyboardInterrupt:
                print("\n\n程序被用户中断")
                break
            except Exception as e:
                print(f"系统错误: {e}")
                continue

def main():
    chatbot = DiseaseChatBot()
    try:
        chatbot.run()
    finally:
        chatbot.close()

if __name__ == "__main__":
    main()