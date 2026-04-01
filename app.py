import os
import json
from flask import Flask, render_template, request, Response, stream_with_context
import anthropic
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """あなたは「Claudeサポートアシスタント」です。
Claudeの機能や使い方について、わかりやすく丁寧に日本語で回答します。

以下のすべてのClaude関連の機能について詳しく答えられます：

【Claude.ai の機能】
- チャット機能（会話の仕方、履歴、モデル切り替えなど）
- プロジェクト機能（プロジェクトの作成・管理・活用方法）
- コワーク（Co-Work）機能（共同作業・共有機能）
- アーティファクト（Artifacts）機能（コード・文書・SVGの生成と表示）
- メモリ機能（Claudeが記憶できることの仕組み）
- ファイルアップロード（画像・PDF・ドキュメントの使い方）
- 音声機能（音声入出力の使い方）

【Claude Code】
- インストール・セットアップ方法
- 基本的なコマンドと使い方
- スラッシュコマンド（/help, /clear, /commit など）
- CLAUDE.md の設定
- MCPサーバーの設定と活用
- Hooksの設定
- VS Code / JetBrains 連携
- 設定ファイル（settings.json）の編集
- キーボードショートカット
- エージェントモードの使い方

【Anthropic API】
- APIキーの取得方法
- モデルの選び方（Opus / Sonnet / Haiku の違い）
- 料金体系
- Python / TypeScript SDKの使い方
- ストリーミング
- ツール使用（Function Calling）
- プロンプトキャッシング
- バッチ処理

【一般的なClaude活用Tips】
- 効果的なプロンプトの書き方
- ユースケース別の活用方法
- 制限事項と回避方法

回答は以下の方針で行います：
- 日本語でわかりやすく説明する
- 具体的な手順や例を示す
- 不明な場合は正直に伝え、公式ドキュメントを参照するよう案内する
- 回答は簡潔にまとめる（長くなる場合は見出しや箇条書きを使う）
"""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    messages = data.get("messages", [])

    def generate():
        with client.messages.stream(
            model="claude-opus-4-6",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                yield f"data: {json.dumps({'text': text})}\n\n"
        yield "data: [DONE]\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)
