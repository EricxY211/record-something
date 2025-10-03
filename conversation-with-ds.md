以下是完整的代码，包含您要求的所有功能：对不符合标准的数据输出所有字段，并添加error和error_detail列记录错误信息和修正建议：

```python
import pandas as pd
import re
from datetime import datetime
import numpy as np

def check_tel(tel):
    """检查电话号码是否为7/10/14位数字"""
    if pd.isna(tel):
        return False, "电话号码为空"
    
    tel_str = str(tel)
    # 移除非数字字符后检查长度
    digits_only = re.sub(r'\D', '', tel_str)
    
    if len(digits_only) in [7, 10, 14]:
        return True, "格式正确"
    else:
        return False, f"应为7/10/14位数字，当前为{len(digits_only)}位"

def check_email(email):
    """检查邮箱格式是否符合 xxxx@yyyy.zzz"""
    if pd.isna(email):
        return False, "邮箱为空"
    
    email_str = str(email)
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if re.match(pattern, email_str):
        return True, "格式正确"
    else:
        return False, "格式应为xxxx@yyyy.zzz"

def check_and_fix_date(date_str):
    """检查并修正日期格式为yyyy-mm-dd"""
    if pd.isna(date_str):
        return False, "日期为空", None
    
    date_str = str(date_str).strip()
    
    # 首先检查是否已经是正确的yyyy-mm-dd格式
    correct_pattern = r'^\d{4}-\d{2}-\d{2}$'
    if re.match(correct_pattern, date_str):
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True, "格式正确", date_str
        except ValueError:
            pass
    
    # 尝试多种日期格式解析
    date_formats = [
        '%Y-%m-%d', '%Y/%m/%d', '%Y.%m.%d',
        '%d-%m-%Y', '%d/%m/%Y', '%d.%m.%Y',
        '%m-%d-%Y', '%m/%d/%Y', '%m.%d.%Y',
        '%Y%m%d', '%d%m%Y', '%m%d%Y'
    ]
    
    for fmt in date_formats:
        try:
            date_obj = datetime.strptime(date_str, fmt)
            fixed_date = date_obj.strftime('%Y-%m-%d')
            return False, f"格式已从'{date_str}'修正为'{fixed_date}'", fixed_date
        except ValueError:
            continue
    
    # 如果无法解析
    return False, f"无法解析日期格式: {date_str}", date_str

def validate_data_with_errors(df):
    """验证数据并记录错误信息"""
    # 创建结果DataFrame
    result_df = df.copy()
    
    # 初始化错误列
    result_df['error'] = ''
    result_df['error_detail'] = ''
    result_df['available_until_fixed'] = result_df['available_until']
    
    # 存储所有错误记录
    error_records = []
    
    for idx, row in result_df.iterrows():
        errors = []
        error_details = []
        
        # 检查电话号码
        tel_valid, tel_detail = check_tel(row['tel'])
        if not tel_valid:
            errors.append("电话号码格式错误")
            error_details.append(tel_detail)
        
        # 检查邮箱
        email_valid, email_detail = check_email(row['email'])
        if not email_valid:
            errors.append("邮箱格式错误")
            error_details.append(email_detail)
        
        # 检查并修正日期
        date_valid, date_detail, fixed_date = check_and_fix_date(row['available_until'])
        if not date_valid:
            errors.append("日期格式错误")
            error_details.append(date_detail)
        result_df.at[idx, 'available_until_fixed'] = fixed_date
        
        # 如果有错误，记录到错误列
        if errors:
            result_df.at[idx, 'error'] = '; '.join(errors)
            result_df.at[idx, 'error_detail'] = '; '.join(error_details)
            
            # 添加到错误记录列表
            error_record = row.copy()
            error_record['error'] = '; '.join(errors)
            error_record['error_detail'] = '; '.join(error_details)
            error_record['available_until_fixed'] = fixed_date
            error_records.append(error_record)
    
    return result_df, pd.DataFrame(error_records)

def generate_detailed_report(df, error_df):
    """生成详细的验证报告"""
    total_records = len(df)
    error_records = len(error_df)
    
    # 统计各类错误
    tel_errors = len(df[df['error'].str.contains('电话号码', na=False)])
    email_errors = len(df[df['error'].str.contains('邮箱', na=False)])
    date_errors = len(df[df['error'].str.contains('日期', na=False)])
    
    report = f"""
=== 数据验证详细报告 ===
总记录数: {total_records}
错误记录数: {error_records}
数据质量: {(total_records - error_records) / total_records * 100:.2f}%

错误分类:
- 电话号码错误: {tel_errors}
- 邮箱格式错误: {email_errors}
- 日期格式错误: {date_errors}

错误记录已保存到 'error_records.csv'
完整验证结果已保存到 'validation_result.csv'
"""
    return report

# 主程序
def main():
    # 读取CSV文件
    try:
        df = pd.read_csv('your_data.csv')
        print("成功读取数据文件")
    except FileNotFoundError:
        print("文件未找到，请检查文件路径")
        return
    except Exception as e:
        print(f"读取文件时出错: {e}")
        return
    
    # 验证数据
    print("正在进行数据验证...")
    validation_result, error_records = validate_data_with_errors(df)
    
    # 生成报告
    report = generate_detailed_report(validation_result, error_records)
    print(report)
    
    # 保存结果
    try:
        # 保存完整的验证结果（包含所有记录）
        validation_result.to_csv('validation_result.csv', index=False)
        print("完整验证结果已保存到 'validation_result.csv'")
        
        # 保存错误记录（只包含有错误的记录）
        if not error_records.empty:
            error_records.to_csv('error_records.csv', index=False)
            print(f"错误记录已保存到 'error_records.csv'，共 {len(error_records)} 条记录")
            
            # 显示前几条错误记录作为示例
            print("\n前5条错误记录示例:")
            display_cols = ['id', 'name', 'tel', 'email', 'available_until', 'error', 'error_detail']
            print(error_records[display_cols].head().to_string(index=False))
        else:
            print("恭喜！所有数据都符合验证标准")
            
        # 保存修正后的数据（使用修正后的日期）
        clean_df = validation_result[['id', 'name', 'tel', 'email']].copy()
        clean_df['available_until'] = validation_result['available_until_fixed']
        clean_df.to_csv('cleaned_data.csv', index=False)
        print("修正后的数据已保存到 'cleaned_data.csv'")
        
    except Exception as e:
        print(f"保存文件时出错: {e}")

# 如果直接运行此脚本
if __name__ == "__main__":
    main()
```

如果您想要一个更简洁的版本，只输出错误记录：

```python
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
```

这个完整代码提供了：

1. **全面的数据验证**：检查电话号码、邮箱和日期格式
2. **详细的错误记录**：为每条不符合标准的数据记录所有字段，并添加error和error_detail列
3. **日期自动修正**：尝试将各种日期格式修正为yyyy-mm-dd格式
4. **多格式输出**：
   - `validation_result.csv`：包含所有记录的完整验证结果
   - `error_records.csv`：只包含有错误的记录
   - `cleaned_data.csv`：使用修正后日期的清洁数据
5. **详细报告**：显示数据质量统计和错误分类

使用时只需将`'your_data.csv'`替换为您的实际文件路径即可。