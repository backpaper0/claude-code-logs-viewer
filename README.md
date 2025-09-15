# Claude Code Logs Viewer

Claude Code のセッションログを閲覧・探索するための Streamlit ベースの Web アプリケーションです。直感的なインターフェースと包括的なツール可視化機能を提供します。

## 機能

- **セッション管理**: プロジェクト別に整理された Claude Code セッションの閲覧とナビゲーション
- **メッセージ可視化**: 適切なフォーマットとタイムスタンプを持つ会話の表示
- **ツール統合**: 以下を含む Claude Code ツールの視覚的表現:
  - Bash コマンド実行と結果
  - ファイル操作（Edit、MultiEdit、Read、Write）
  - 検索ツール（Glob、Grep）
  - ステータス表示付きタスク管理（TodoWrite）
  - Web フェッチその他の専用ツール
- **インタラクティブナビゲーション**: URL ベースのセッションナビゲーション、展開/折りたたみ可能なビュー
- **リアルタイム更新**: 更新タイムスタンプ付きセッションリスト

## インストール

### 必要条件

- Python 3.12 以上
- uv パッケージマネージャー

### セットアップ

1. リポジトリをクローン:
```bash
git clone <repository-url>
cd claude-code-logs-viewer
```

2. 依存関係をインストール:
```bash
uv sync
```

## 使用方法

### アプリケーションの起動

Streamlit アプリケーションを開始:
```bash
uv run task main
```

または代わりに:
```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8502
```

アプリケーションは `http://localhost:8502` で利用できます

### 設定

アプリケーションはデフォルトで `~/.claude/projects` にある Claude Code セッションログを探します。これは `PROJECTS_DIR` 環境変数で設定可能です。

### ナビゲーション

1. **ホームページ**: アプリケーションと設定の概要
2. **サイドバー**: タイムスタンプ付きプロジェクトとセッションの閲覧
3. **セッションビュー**: メッセージとツール実行の詳細表示
4. **展開可能ツール**: ツールの詳細と結果の展開/折りたたみ

## 開発

### コマンド

- **型チェック**: `uv run ty check`
- **リンティング**: `ruff check`
- **フォーマット**: `ruff format`

### アーキテクチャ

アプリケーションはモジュラーアーキテクチャに従います:

- **`app.py`**: UI レンダリングを含むメインの Streamlit アプリケーション
- **`sessions.py`**: セッションの検索と管理
- **`messages.py`**: JSONL パースとメッセージモデリング
- **`settings.py`**: 設定管理

### 新しいツールサポートの追加

新しい Claude Code ツールの可視化を追加するには:

1. ツール入力表示のために `render_tool_use()` にケースを追加
2. 出力表示のためにツール結果セクションに対応するケースを追加
3. 展開可能セクションとコードハイライトの既存パターンに従う

## データ形式

アプリケーションは JSONL 形式の Claude Code セッションログを読み取ります。各行にはメッセージまたはツール結果を表す JSON オブジェクトが含まれています。セッションは以下の構造で整理されています:

```
~/.claude/projects/
├── project-name-1/
│   ├── session-id-1.jsonl
│   └── session-id-2.jsonl
└── project-name-2/
    └── session-id-3.jsonl
```
