"""操作区分の正本と配送要約が権限境界を保持する。"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class OperationConfirmationPolicyTests(unittest.TestCase):
    def test_agent_roles_respect_issue_closure_confirmation(self):
        implementer = (ROOT / '.ai/agents/issue-implementer.md').read_text(encoding='utf-8')
        reviewer = (ROOT / '.ai/agents/pr-reviewer.md').read_text(encoding='utf-8')
        self.assertIn('Issue の自動クローズは事前確認を要する', implementer)
        self.assertIn('それ以外は自動クローズしない参照', implementer)
        self.assertIn('未承認のクローズを依頼しない', reviewer)

    def test_pipeline_requires_confirmation_for_automatic_closure(self):
        text = (ROOT / '.ai/skills/issue-pipeline/SKILL.md').read_text(encoding='utf-8')
        section = text.split('### ②-d オーナーによるマージ → クローズ', 1)[1].split('\n## ', 1)[0]
        for phrase in ('PR の merge は PR をクローズ', 'Issue をクローズする前',
                       'merge 時の自動クローズも同様に事前確認',
                       '承認がなければ自動クローズしない参照'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)

    def test_issue_creation_skill_preserves_scope_and_unresolved_choices(self):
        text = (ROOT / '.ai/skills/gh-create-issue/SKILL.md').read_text(encoding='utf-8')
        for phrase in ('依頼内の非破壊の通常操作は追加の事前確認なく',
                       '対象と操作が依頼の範囲に一致', 'ユーザーの選択を得る',
                       '推奨値の確認・承認要求・起票停止をしない',
                       'オーナー指定を優先し、未指定なら',
                       'owner が理由と先送りを明示承認した場合だけ設定',
                       '管理値はレポート・意思決定支援の評価情報であり、着手認可ではない',
                       '追加の実行確認を求めず',
                       'Issue のクローズとAC文言の追加・変更・削除',
                       'AC文言変更を除き追加確認を要しない',
                       'clean後の充足済みAC checkbox付与'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_issue_selection_is_not_delegated_by_management_metadata(self):
        for path, phrases in (
            ('.ai/guidance/common.md', ('着手順の決定はオーナー専権', '明示指示のない対象に着手しない', '着手認可の代替にならない')),
            ('.ai/skills/issue-pipeline/SKILL.md', ('未承認の Issue を自動選択・着手しない', '着手認可の代替ではない', '同じ着手判断を再質問しない', '未承認の対象や順序・範囲の変更は新たな承認', 'CP/VD の承認・機械ゲートその他の必須条件は省略しない')),
            ('.claude/hooks/governance-directives.md', ('着手 Issue・対応内容・順序の決定はオーナー専権', 'ゲート ALLOW・起票許可は着手認可ではない')),
            ('.claude/agents/gh-create-issue.md', ('確認のための `QUESTIONS` を返さない',)),
            ('.ai/troubleshooting/gh-create-issue.md', ('通常値の確認を求めない',)),
            ('.ai/skills/weekly-report/SKILL.md', ('オーナーの着手決定とは区別する',)),
            ('project_status_sync/README.md', ('`Ready` は依存関係上の状態であり、オーナーの着手認可ではない',)),
        ):
            for phrase in phrases:
                with self.subTest(path=path, phrase=phrase):
                    self.assertIn(phrase, (ROOT / path).read_text(encoding='utf-8'))

    def test_creation_metadata_and_owner_approval_are_separate(self):
        skill = (ROOT / '.ai/skills/gh-create-issue/SKILL.md').read_text(encoding='utf-8')
        for row in (
            '| オーナー指定あり | 指定値を設定 | write 前に停止 |',
            '| オーナー指定なし | AI 推奨値を設定、承認不要 | write 前に停止 |',
            '| Deferred を明示承認済み | 承認済み先送り・日付を設定 | write 前に停止 |',
            '| Deferred 以外かつ日付の明示指定あり | 指定日を設定 | write 前に停止 |',
            '| Deferred 以外かつ日付の明示指定なし | 設定不要 | 設定不要 |',
        ):
            self.assertIn(row, skill)
        self.assertNotIn('通常の Priority/Horizon の field/option の欠落・不一致だけでは停止・質問せず', skill)
        self.assertIn('必要な field/option の解決・設定に失敗した場合は後続 write を停止', skill)

    def test_common_policy_covers_normal_and_restricted_operations(self):
        text = (ROOT / '.ai/guidance/common.md').read_text(encoding='utf-8')
        for phrase in (
            '対象 repo・branch・PR・Issue が一致', '非破壊', '結果を事後報告',
            'non-force push', 'PR 作成', 'Issue 作成', 'CI/check 実行・再実行',
            '依頼範囲外は停止', 'PR merge／auto-merge を実行しない',
            'force push', '個別操作の明示指示', '公開設定・アクセス権変更',
            '本番デプロイ', '第三者へのメール・DM', '機械的な承認ゲート',
            'Issue・PR のクローズ', '受け入れ基準（AC）の文言追加・変更・削除',
            'レビューが clean となった後に主文脈が',
            '事前確認不要',
            '対象と内容が一致する明示的な指示・承認',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_delivery_summary_preserves_boundaries(self):
        text = (ROOT / '.claude/hooks/governance-directives.md').read_text(encoding='utf-8')
        section = text.split('12. **オーナーへの報告', 1)[1].split('\n13.', 1)[0]
        for phrase in ('非破壊', '事後報告', '依頼範囲外は停止', '個別の明示指示',
                       'force push', 'remote branch 削除', '履歴改変', '大量削除',
                       'Issue・PR のクローズ', 'AC 文言追加・変更・削除',
                       'チェック付与だけは事前確認不要',
                       '原則事前確認', 'AI の merge は禁止', '機械ゲート'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)
