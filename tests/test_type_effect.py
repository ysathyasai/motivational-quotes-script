import io
import unittest
from unittest.mock import Mock, patch

import Motivational_Quotes as app


class TtyBuffer(io.StringIO):
    def isatty(self):
        return True


class TypeEffectTests(unittest.TestCase):
    def test_redirected_output_uses_one_write_and_never_sleeps(self):
        target = Mock(wraps=io.StringIO())
        target.isatty.return_value = False
        with patch.object(app.sys, "stdout", target), patch.object(app.time, "sleep") as sleep:
            app.type_effect("One quote.\n")
        target.write.assert_called_once_with("One quote.\n")
        target.flush.assert_called_once()
        sleep.assert_not_called()

    def test_interactive_terminal_still_types_each_character(self):
        target = TtyBuffer()
        with patch.object(app.sys, "stdout", target), patch.object(app.time, "sleep") as sleep:
            app.type_effect("Hi", delay=0.01)
        self.assertEqual(target.getvalue(), "Hi")
        self.assertEqual([args.args for args in sleep.call_args_list], [(0.01,), (0.01,)])

    def test_zero_delay_writes_once_even_on_a_terminal(self):
        target = Mock(wraps=TtyBuffer())
        target.isatty.return_value = True
        with patch.object(app.sys, "stdout", target), patch.object(app.time, "sleep") as sleep:
            app.type_effect("Hi", delay=0)
        target.write.assert_called_once_with("Hi")
        target.flush.assert_called_once()
        sleep.assert_not_called()
