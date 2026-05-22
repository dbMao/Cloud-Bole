import os
import glob

def merge_markdown_files(source_dir, output_filepath):
    """
    将指定目录下的所有 .md 文件合并为一个单一的 .md 文件。
    """
    # 找到目录下所有的 .md 文件
    search_pattern = os.path.join(source_dir, "*.md")
    md_files = glob.glob(search_pattern)
    
    if not md_files:
        print(f"⚠️ 在 {source_dir} 目录下没有找到任何 .md 文件！")
        return

    print(f"🔍 扫描到 {len(md_files)} 个碎片文件，准备开始聚合...")

    # 打开目标输出文件（追加或覆写模式，这里用 'w' 覆写）
    with open(output_filepath, 'w', encoding='utf-8') as outfile:
        for file_path in md_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as infile:
                    content = infile.read()
                    
                    # 写入当前文件内容
                    outfile.write(content)
                    
                    # 极其重要：在每个文件合并之间，加上分隔符和足够的换行，防止 Q&A 粘连！
                    outfile.write("\n\n---\n\n") 
                    print(f"✅ 成功合并: {os.path.basename(file_path)}")
            except Exception as e:
                print(f"❌ 读取 {file_path} 失败: {e}")

    print(f"🎉 聚合完成！重型装甲文件已生成: {output_filepath}")

# ==========================================
# 🎯 靶场执行区
# ==========================================
if __name__ == "__main__":
    # 第一步：指定你散装文件的存放目录（比如你临时建一个 temp_vue 文件夹放那些碎文件）
    input_directory = "./RAG/data/bronze_raw/frontend/react" 
    
    # 第二步：指定合并后的成品文件放到哪里（直接指向咱们规划好的青铜区）
    output_file = "./RAG/data/bronze_raw/frontend/react_framework.md"
    
    # 确保输出目录存在
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    merge_markdown_files(input_directory, output_file)