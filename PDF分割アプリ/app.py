import streamlit as st
import fitz  # PyMuPDF
import io
import zipfile

st.set_page_config(page_title="PDF Chapter Splitter", page_icon="🚀")

st.title("🚀 JAXA探査シナリオ 分割ツール")
st.write("PDFをアップロードすると、しおり（章）ごとに自動分割してZIPでまとめます。")

uploaded_file = st.file_uploader("PDFファイルをアップロードしてください", type="pdf")

if uploaded_file is not None:
    with st.spinner("解析中..."):
        # PDFをメモリ上に読み込む
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        toc = doc.get_toc()  # しおり取得

        if not toc:
            st.error("しおりが見つかりませんでした。")
        else:
            # 第一階層のしおりのみ抽出
            chapters = [item for item in toc if item[0] == 1]
            st.success(f"{len(chapters)} 個の章を検出しました。")

            # ZIPファイル作成
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED) as zip_file:
                for i, chapter in enumerate(chapters):
                    level, title, start_page = chapter
                    end_page = chapters[i+1][2] - 1 if i + 1 < len(chapters) else len(doc)
                    
                    # 章ごとのPDF生成
                    new_doc = fitz.open()
                    new_doc.insert_pdf(doc, from_page=start_page-1, to_page=end_page-1)
                    
                    # PDFをメモリに書き出す
                    pdf_bytes = new_doc.tobytes()
                    safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '_')]).strip()
                    zip_file.writestr(f"{i+1:02d}_{safe_title}.pdf", pdf_bytes)
                    new_doc.close()

            st.download_button(
                label="分割したPDF(ZIP)をダウンロード",
                data=zip_buffer.getvalue(),
                file_name="split_jaxa_scenario.zip",
                mime="application/zip"
            )
        doc.close()
