from models import WorkoutCategory, WorkoutItem
from extensions import db

def init_categories():
    categories_data = [
        {
            'name': '有氧',
            'description': '有氧运动，提高心肺功能',
            'items': ['跑步', '游泳', '骑自行车', '跳绳', '椭圆机', '划船机', '爬楼梯', '有氧舞蹈']
        },
        {
            'name': '无氧',
            'description': '无氧运动，增强肌肉力量',
            'items': ['深蹲', '硬拉', '卧推', '引体向上', '俯卧撑', '平板支撑', '卷腹', '举重']
        },
        {
            'name': '健美',
            'description': '健美训练，塑造完美体型',
            'items': ['胸部训练', '背部训练', '肩部训练', '手臂训练', '腿部训练', '核心训练', '全身训练', 'HIIT']
        }
    ]
    
    for cat_data in categories_data:
        category = WorkoutCategory.query.filter_by(name=cat_data['name']).first()
        if not category:
            category = WorkoutCategory(name=cat_data['name'], description=cat_data['description'])
            db.session.add(category)
            db.session.flush()
            
            for item_name in cat_data['items']:
                item = WorkoutItem.query.filter_by(name=item_name, category_id=category.id).first()
                if not item:
                    item = WorkoutItem(name=item_name, category_id=category.id)
                    db.session.add(item)
    
    db.session.commit()
    print('Categories and items initialized.')
