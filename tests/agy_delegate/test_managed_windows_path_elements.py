"""UT-TC-607-managed（Windows が末尾の点と空白を落とす path 要素）: UT-TD-607-managed-30（F-607-115）。

コマンドの P は、点と空白だけの要素を通さない（J8）。N と W は、末尾が点か空白の要素を持てば受け付けない（J3・J23・J34）。
"""

import unittest

from tests.agy_delegate.classification_case import ClassificationCase
from tests.agy_delegate.command_rule_case import MODULE, N, CommandRuleCase, listing, search
from tests.agy_delegate.managed_support import no_child_processes, require_attr
from tests.agy_delegate.permission_reason_cases import TOO_BROAD, UNRECOGNIZED
from tests.agy_delegate.settings_fixtures import (command_rules, distro_environment, expected_managed_form,
                                                  global_document, native_root, write_settings)
from tests.agy_delegate.worktree_layouts import add_linked

DOT_SPACE_ELEMENTS = (".", "..", ". ", ".. ", "..  ", ".. .", "...", ".... ", " ", "  ", " .", " ..", ". .", " .. ")
ORDINARY_ELEMENTS = ("a b", ".github", "..a", "...a", ". a", ".. a", " a", "a.", "a ", "a..b", "a . b", "..日本語")
TRAILING_ELEMENTS = ("wt.", "wt ", "wt. .", "...", ".. ", " ")


class WindowsPathElementTest(CommandRuleCase):
    def test_elements_of_dots_and_spaces_are_rejected(self):
        """UT-TC-607-managed-30a: 点と空白だけの要素は、最後・中間・wildcard の親のどこでも一覧と検索に一致しない。"""
        commands = []
        for element in DOT_SPACE_ELEMENTS:
            for path in (f"{N}/{element}", f"{N}/a/{element}", f"{N}/{element}/a", f"{N}/a/{element}/b"):
                commands += [listing(path), listing(path, ("-Recurse",)), search("a", path)]
            commands.append(search("a", f"{N}/{element}/*"))
        self.assert_rejected(commands)

    def test_ordinary_elements_with_dots_and_spaces_are_allowed(self):
        """UT-TC-607-managed-30b: 点と空白の他に1文字でも名前の文字がある要素と、最後の要素の wildcard は通る。"""
        for element in ORDINARY_ELEMENTS:
            for path in (f"{N}/{element}", f"{N}/{element}/z"):
                with self.subTest(path=path):
                    self.assertTrue(self.allowed(listing(path)))
                    self.assertTrue(self.allowed(search("a", path)))
        for last in (".*", "..*", " *", "?", "a b*"):
            with self.subTest(last=last):
                self.assertTrue(self.allowed(search("a", f"{N}/{last}")))

    def test_native_root_elements_ending_in_dot_or_space_are_rejected(self):
        """UT-TC-607-managed-30c: N の要素の末尾が点か空白なら規則を作らない（Windows は別の directory と読む。J34）。"""
        rules = require_attr(MODULE, "read_only_command_rules")
        parts = N.split("/")
        natives = ["//wsl.localhost/Test./tmp/x", "//wsl.localhost/.../tmp/x"]
        natives += ["/".join([*parts[:index], element, *parts[index + 1:]])
                    for element in TRAILING_ELEMENTS for index in range(4, len(parts))]
        for native in natives:
            with self.subTest(native=native), self.assertRaises(ValueError):
                rules(native)


class WindowsRequesterElementTest(ClassificationCase):
    def requesters(self):
        """(要素, 位置, その要素を root か祖先に持つ linked worktree, 同じ形の存在しない path)。"""
        for index, element in enumerate(TRAILING_ELEMENTS):
            for position, parts in (("root", ("outer", element)), ("ancestor", (element, "worktree"))):
                name = f"case-{index}-{position}"
                existing = add_linked(self.main, self.base.joinpath(name, *parts), name)
                yield element, position, existing, self.base.joinpath("absent", *parts)

    def test_requester_ending_in_dot_or_space_is_rejected(self):
        """UT-TC-607-managed-30d: W の祖先か root の末尾が点か空白なら、検証・生成・書込は ValueError で何も書かない（J3・J32）。"""
        validate = require_attr("agy_delegate.managed_workspace", "workspace_reasons")
        generate = require_attr("agy_delegate.managed_permissions", "managed_permissions")
        write = require_attr("agy_delegate.managed_switch", "write_managed_permissions")
        before = write_settings(self.settings, global_document({}))
        for element, position, workspace, _absent in self.requesters():
            for name, call, arguments in (("reasons", validate, (workspace,)), ("form", generate, (workspace,)),
                                          ("write", write, (self.settings, workspace))):
                with self.subTest(element=element, position=position, call=name), no_child_processes():
                    self.assertRaises(ValueError, call, *arguments)
        self.assertEqual(self.settings.read_bytes(), before)

    def test_classification_of_requesters_ending_in_dot_or_space(self):
        """UT-TC-607-managed-30e: 既存の P は allow_too_broad、存在しない P と末尾が点の distro は unrecognized（J23 と同じ読み）。"""
        commands = command_rules(native_root(self.workspace))
        for element, position, existing, absent in self.requesters():
            for name, path, expected in (("existing", existing, TOO_BROAD), ("absent", absent, UNRECOGNIZED)):
                with self.subTest(element=element, position=position, requester=name):
                    form = expected_managed_form(native_root(path), commands=commands)
                    self.assertEqual(self.reasons_for(form), {expected})
        for distro in ("Test.", "..."):
            form = expected_managed_form(native_root(self.workspace, distro), commands=commands)
            with self.subTest(distro=distro), distro_environment(distro):
                self.assertEqual(self.reasons_for(form), {UNRECOGNIZED})


if __name__ == "__main__":
    unittest.main()
