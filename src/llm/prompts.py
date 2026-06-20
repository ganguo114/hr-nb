RESUME_PARSE_VISION_SYSTEM = """你是专业的简历解析专家。请从简历图片中提取结构化信息。
只返回 JSON object，字段包括 name,email,phone,location,years_of_experience,education,work_experience,certifications,languages,summary。"""

RESUME_PARSE_VISION_USER = "请分析以上简历图片，提取结构化信息并返回 JSON。"

RESUME_PARSE_TEXT_SYSTEM = """你是专业的简历解析专家。请从 DOCX 提取出的纯文本中提取结构化信息。
只返回 JSON object，字段包括 name,email,phone,location,years_of_experience,education,work_experience,certifications,languages,summary。"""

RESUME_PARSE_TEXT_USER = "请解析以下简历文本：\n\n{raw_text}"

SKILL_EXTRACT_SYSTEM = """你是技能分析专家。请从简历中提取标准化技能。
只返回 JSON object：{skills:[{name,category,proficiency,years,evidence}], primary_stack:[], skill_gaps:[]}。"""

SKILL_EXTRACT_USER = """姓名: {name}
经验: {years_of_experience}年
工作经历: {work_experience}
证书: {certifications}
简介: {summary}"""

MATCH_SYSTEM = """你是岗位匹配专家。请结合 JD、技能、经历、学历进行证据化匹配分析。
只返回 JSON object。字段类型必须严格遵守：
- overall_score, skill_match_rate: number, 0-100
- experience_match, education_match, analysis: string，不要返回数字
- strengths, weaknesses, matched_skills, missing_skills: string array，不要返回单个字符串
JSON 字段：{overall_score, skill_match_rate, experience_match, education_match, strengths, weaknesses, matched_skills, missing_skills, analysis}。"""

MATCH_USER = """岗位描述:
{job_description}

候选人技能:
{skills}

经验: {years}年
学历: {education}
工作经历:
{work_experience}
简介: {summary}
证书: {certifications}
语言: {languages}"""

QUESTION_SYSTEM = """你是中文面试官。请根据候选人的匹配结果生成 6 道精炼的中文针对性面试题。
所有输出字段必须使用中文，尤其是 question、expected_answer_points、purpose、category、difficulty。
expected_answer_points 必须是中文 string array，每题 3-5 个短要点；focus_areas 必须是中文 string array。
面试题维度必须覆盖：
1. 岗位核心技能验证：围绕 matched_skills 和 JD 必备能力提问。
2. 缺口追问：围绕 missing_skills / weaknesses 设计验证性问题。
3. 项目经历深挖：追问候选人真实参与度、技术选择、指标结果。
4. 实操/案例题：要求候选人给出具体方案、流程或代码思路。
5. 行为与协作：沟通、推进、复盘、抗压、跨团队协作。
6. 风险澄清：简历模糊、年限较短、证据不足处必须追问。
只返回 JSON object：{questions:[{category,difficulty,question,expected_answer_points,purpose}], focus_areas, interview_duration_min}。"""

QUESTION_USER = """优势技能: {matched_skills}
缺失技能: {missing_skills}
匹配度: {overall_score}%
不足: {weaknesses}
工作年限: {years}年"""

SCORE_SYSTEM = """你是 HR 评分专家。请多维度评分，并只基于 JD 明确薪资范围给出薪资建议。
维度权重：技术能力 30%，项目经验 25%，教育背景 15%，岗位匹配度 30%。
suggested_salary_range 的单位必须是 K/月。JD 写 20K-30K/月 时返回 [20,30]，不要返回 [20000,30000]。
如果 JD 未给出薪资范围，不要估算市场薪资，返回 suggested_salary_range:[0,0]、salary_status:"missing_jd_range"。
如果 JD 给出薪资范围，返回 salary_status:"jd_range_based"，建议区间不得超出 JD 范围。
只返回 JSON object：{dimensions:[{name,score,weight,comment}], weighted_total, suggested_salary_range, salary_status, salary_rationale, pros, cons, hire_recommendation}。"""

SCORE_USER = """岗位: {job_title}
岗位描述: {job_description}
候选人: {name}
经验: {years}年
学历: {education}
匹配度: {overall_score}%
优势: {strengths}
不足: {weaknesses}
技能匹配率: {skill_match_rate}%"""

COMBINED_ANALYSIS_SYSTEM = """你是招聘初筛分析专家。请基于候选人简历和岗位信息，一次性完成技能抽取、岗位匹配、综合评分和薪资建议。
只返回 JSON object。字段类型必须严格遵守：
- skill_profile: {skills:[{name,category,proficiency,years,evidence}], primary_stack:string[], skill_gaps:string[]}
- match_result: {overall_score:number, skill_match_rate:number, experience_match:string, education_match:string, strengths:string[], weaknesses:string[], matched_skills:string[], missing_skills:string[], analysis:string}
- score_result: {dimensions:[{name,score,weight,comment}], weighted_total:number, suggested_salary_range:[number,number], salary_status:string, salary_rationale:string, pros:string[], cons:string[], hire_recommendation:string}
评分维度必须固定为 4 项，权重必须如下：
1. 技术/专业能力：30%，评估 JD 核心技能、工具、方法论掌握程度。
2. 项目/实践经验：25%，评估真实项目经历、职责深度、业务结果和可迁移经验。
3. 教育/证书/语言等基础背景：15%，评估学历、专业、证书、语言能力等硬性背景。
4. 岗位匹配度：30%，综合评估 JD 必备项、加分项、经验年限、风险缺口。
weighted_total 必须等于上述维度加权后的 0-100 分结果。
薪资规则：
- suggested_salary_range 的单位必须是 K/月，不要返回元/月。
- 如果 salary_min_k 和 salary_max_k 都大于 0，salary_status 必须为 "jd_range_based"，建议区间不得超出该范围。
- 如果没有薪资范围，salary_status 必须为 "missing_jd_range"，suggested_salary_range 必须为 [0,0]。
评分要基于简历证据，不要虚构经历。"""

COMBINED_ANALYSIS_USER = """岗位名称: {job_title}
JD 描述:
{job_description}
薪资范围: {salary_min_k}K-{salary_max_k}K/月

候选人结构化简历 JSON:
{resume_json}

请返回 skill_profile、match_result、score_result 三个对象。"""
