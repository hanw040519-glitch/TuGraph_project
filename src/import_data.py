from neo4j import GraphDatabase

URI = "bolt://121.40.57.28:7687"
AUTH = ("admin", "!RIhbKn75pOohc3Wy")
GRAPH_NAME = "default"

class TuGraphImporter:
    def __init__(self):
        self.driver = GraphDatabase.driver(URI, auth=AUTH)
        
    def close(self):
        self.driver.close()
    
    def drop_all(self):
        print("删除所有数据和标签")
        with self.driver.session(database=GRAPH_NAME) as session:
            try:
                session.run("CALL db.dropDB()")
                print("数据库重置成功")
            except Exception as e:
                print(f"重置失败: {e}")
    
    def create_schema(self):
        print("\n创建Schema")
        with self.driver.session(database=GRAPH_NAME) as session:
            try:
                session.run(
                    "CALL db.createVertexLabel('Disease', 'id', 'id', 'INT32', false, "
                    "'name', 'STRING', false, 'alias', 'STRING', false, 'part', 'STRING', false, "
                    "'age_group', 'STRING', false, 'infection', 'STRING', false, 'insurance', 'STRING', false, "
                    "'department', 'STRING', false, 'symptom', 'STRING', false, 'complication', 'STRING', false, "
                    "'treatment', 'STRING', false, 'drug', 'STRING', false, 'period', 'STRING', false, "
                    "'rate', 'STRING', false, 'money', 'STRING', false)"
                )
                print("Disease标签创建成功")
            except Exception as e:
                print(f"Disease标签失败: {e}")
            
            try:
                session.run(
                    "CALL db.createEdgeLabel('HAS_COMPLICATION', '[[\"Disease\",\"Disease\"]]', "
                    "'relation', 'STRING', false)"
                )
                print("HAS_COMPLICATION标签创建成功")
            except Exception as e:
                print(f"HAS_COMPLICATION标签失败: {e}")
            
            try:
                session.run(
                    "CALL db.createEdgeLabel('RELATED_DISEASE', '[[\"Disease\",\"Disease\"]]', "
                    "'relation', 'STRING', false)"
                )
                print("RELATED_DISEASE标签创建成功")
            except Exception as e:
                print(f"RELATED_DISEASE标签失败: {e}")
    
    def import_diseases(self):
        print("\n导入Disease节点")
        diseases = [
            {
                "id": 1, "name": "阳痿", "alias": "勃起功能障碍", 
                "part": "阴茎", "age_group": "成年男性", "infection": "无传染性", 
                "insurance": "非医保疾病", "department": "男科", 
                "symptom": "心理性性功能障碍,男子性功能障碍", 
                "complication": "不育", "treatment": "药物治疗,心理治疗", 
                "drug": "枸橼酸西地那非,他达拉非片", "period": "1-2个月", 
                "rate": "85%", "money": "3000-8000元"
            },
            {
                "id": 2, "name": "乙肝", "alias": "乙型肝炎", 
                "part": "肝", "age_group": "所有人群", "infection": "有传染性", 
                "insurance": "非医保疾病", "department": "传染科", 
                "symptom": "转氨酶增高,肝肿大,肝功能异常", 
                "complication": "肝硬化,肝性脑病", "treatment": "药物治疗,饮食疗法", 
                "drug": "恩替卡韦分散片,碧云砂乙肝颗粒", "period": "3-6月", 
                "rate": "可控", "money": "3000-8000元"
            },
            {
                "id": 3, "name": "癫痫", "alias": "羊癫疯", 
                "part": "颅脑", "age_group": "所有人群", "infection": "无传染性", 
                "insurance": "医保疾病", "department": "神经内科", 
                "symptom": "四肢抽搐,反复高热,惊厥", 
                "complication": "肾衰,抑郁症", "treatment": "药物治疗", 
                "drug": "普瑞巴林胶囊,奥卡西平片", "period": "终身治疗", 
                "rate": "可控", "money": "3000-8000元"
            },
            {
                "id": 4, "name": "糖尿病", "alias": "消渴症", 
                "part": "全身", "age_group": "中老年", "infection": "无传染性", 
                "insurance": "医保疾病", "department": "内分泌科", 
                "symptom": "多饮,多尿,体重下降", 
                "complication": "肾病,视网膜病变", "treatment": "药物治疗,饮食控制", 
                "drug": "胰岛素,二甲双胍", "period": "终身治疗", 
                "rate": "可控", "money": "2000-5000元"
            },
            {
                "id": 5, "name": "高血压", "alias": "高血压病", 
                "part": "心血管", "age_group": "中老年", "infection": "无传染性", 
                "insurance": "医保疾病", "department": "心血管内科", 
                "symptom": "头痛,头晕,心悸", 
                "complication": "心脏病,脑卒中", "treatment": "药物治疗,生活方式干预", 
                "drug": "降压药", "period": "终身治疗", 
                "rate": "可控", "money": "1000-3000元"
            }
        ]
        
        with self.driver.session(database=GRAPH_NAME) as session:
            for disease in diseases:
                try:
                    session.run(
                        "CREATE (d:Disease {id: $id, name: $name, alias: $alias, part: $part, "
                        "age_group: $age_group, infection: $infection, insurance: $insurance, "
                        "department: $department, symptom: $symptom, complication: $complication, "
                        "treatment: $treatment, drug: $drug, period: $period, rate: $rate, money: $money})",
                        **disease
                    )
                    print(f"导入: {disease['name']} (ID: {disease['id']})")
                except Exception as e:
                    print(f"导入失败 {disease['name']}: {e}")
    
    def import_relationships(self):
        print("\n导入疾病关系")
        relationships = [
            {"src": 3, "dst": 4, "type": "HAS_COMPLICATION", "relation": "癫痫可能引发糖尿病"},
            {"src": 4, "dst": 5, "type": "RELATED_DISEASE", "relation": "糖尿病常伴发高血压"},
            {"src": 2, "dst": 4, "type": "HAS_COMPLICATION", "relation": "乙肝可能引发糖尿病"},
            {"src": 1, "dst": 5, "type": "RELATED_DISEASE", "relation": "阳痿与高血压相关"},
            {"src": 5, "dst": 3, "type": "HAS_COMPLICATION", "relation": "高血压可能引发癫痫"}
        ]
        
        with self.driver.session(database=GRAPH_NAME) as session:
            for rel in relationships:
                try:
                    session.run(
                        f"MATCH (a:Disease {{id: $src}}), (b:Disease {{id: $dst}}) "
                        f"CREATE (a)-[r:{rel['type']} {{relation: $relation}}]->(b)",
                        src=rel['src'], dst=rel['dst'], relation=rel['relation']
                    )
                    print(f"关系: {rel['type']}: Disease({rel['src']}) -> Disease({rel['dst']})")
                except Exception as e:
                    print(f"关系失败: {e}")
    
    def verify_data(self):
        print("\n验证数据")
        with self.driver.session(database=GRAPH_NAME) as session:
            result = session.run("MATCH (n:Disease) RETURN count(n) as count")
            count = result.single()['count']
            print(f"疾病节点数量: {count}")
            
            result = session.run("MATCH ()-[r:HAS_COMPLICATION]->() RETURN count(r) as count")
            count1 = result.single()['count']
            result = session.run("MATCH ()-[r:RELATED_DISEASE]->() RETURN count(r) as count")
            count2 = result.single()['count']
            print(f"关系数量: 并发症{count1}个, 相关疾病{count2}个")
            
            print("\n疾病列表:")
            result = session.run(
                "MATCH (n:Disease) RETURN n.id, n.name, n.part, n.department ORDER BY n.id"
            )
            for record in result:
                print(f"  ID: {record['n.id']}, 名称: {record['n.name']}, "
                      f"部位: {record['n.part']}, 科室: {record['n.department']}")
            
            print("\n并发症关系列表:")
            result = session.run(
                "MATCH (a:Disease)-[r:HAS_COMPLICATION]->(b:Disease) "
                "RETURN a.name, r.relation, b.name ORDER BY a.name"
            )
            for record in result:
                print(f"  {record['a.name']} --{record['r.relation']}-> {record['b.name']}")

def main():
    print("TuGraph疾病数据导入")
    
    importer = TuGraphImporter()
    
    try:
        importer.drop_all()
        importer.create_schema()
        importer.import_diseases()
        importer.import_relationships()
        importer.verify_data()
        
        print("\n疾病数据导入完成")
        print("访问 http://localhost:7070 查看疾病图谱")
    finally:
        importer.close()

if __name__ == "__main__":
    main()