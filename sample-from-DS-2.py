import pandas as pd
import re
from datetime import datetime

def comprehensive_data_validation(df):
    """综合数据验证，返回错误记录DataFrame"""
    
    def validate_record(row):
        errors = []
        details = []
        
        # 检查电话号码
        tel = str(row['tel']) if not pd.isna(row['tel']) else ""
        digits_only = re.sub(r'\D', '', tel)
        if len(digits_only) not in [7, 10, 14]:
            errors.append("TEL_FORMAT_ERROR")
            details.append(f"电话号码应为7/10/14位数字，当前为{len(digits_only)}位")
        
        # 检查邮箱
        email = str(row['email']) if not pd.isna(row['email']) else ""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            errors.append("EMAIL_FORMAT_ERROR")
            details.append("邮箱格式应为xxxx@yyyy.zzz")
        
        # 检查并修正日期
        date_str = str(row['available_until']) if not pd.isna(row['available_until']) else ""
        fixed_date = date_str
        date_correct = True
        
        if date_str:
            date_formats = ['%Y-%m-%d', '%Y/%m/%d', '%Y.%m.%d', '%d-%m-%Y', '%d/%m/%Y', '%m-%d-%Y', '%m/%d/%Y']
            for fmt in date_formats:
                try:
                    date_obj = datetime.strptime(date_str, fmt)
                    fixed_date = date_obj.strftime('%Y-%m-%d')
                    if fmt != '%Y-%m-%d':
                        date_correct = False
                        details.append(f"日期已从'{date_str}'修正为'{fixed_date}'")
                    break
                except ValueError:
                    continue
            else:
                # 如果所有格式都不匹配
                errors.append("DATE_FORMAT_ERROR")
                details.append(f"无法识别日期格式: {date_str}")
                date_correct = False
        
        # 如果有错误，返回错误记录
        if errors:
            error_record = row.to_dict()
            error_record['error'] = ' | '.join(errors)
            error_record['error_detail'] = ' | '.join(details)
            error_record['available_until_fixed'] = fixed_date
            return error_record
        
        return None
    
    # 应用验证函数
    error_records = []
    for idx, row in df.iterrows():
        result = validate_record(row)
        if result:
            error_records.append(result)
    
    return pd.DataFrame(error_records)

# 使用示例
df = pd.read_csv('your_data.csv')
error_df = comprehensive_data_validation(df)

if not error_df.empty:
    # 输出错误记录到CSV
    output_columns = ['id', 'name', 'tel', 'email', 'available_until', 'available_until_fixed', 'error', 'error_detail']
    error_df[output_columns].to_csv('data_validation_errors.csv', index=False)
    print(f"发现 {len(error_df)} 条错误记录，已保存到 'data_validation_errors.csv'")
    
    # 显示错误统计
    print("\n错误统计:")
    tel_errors = error_df['error'].str.contains('TEL_FORMAT_ERROR').sum()
    email_errors = error_df['error'].str.contains('EMAIL_FORMAT_ERROR').sum()
    date_errors = error_df['error'].str.contains('DATE_FORMAT_ERROR').sum()
    
    print(f"电话号码错误: {tel_errors}")
    print(f"邮箱格式错误: {email_errors}")
    print(f"日期格式错误: {date_errors}")
else:
    print("所有数据都通过验证！")