import json
import webbrowser

import sublime
import sublime_plugin

_CSS = None
_HELPCARDS = None


def _load_resources():
    global _CSS, _HELPCARDS
    if _CSS is None:
        _CSS = sublime.load_resource('Packages/HScript/commands/helpcard.css')
    if _HELPCARDS is None:
        _HELPCARDS = json.loads(sublime.load_resource('Packages/HScript/commands/helpcards.json'))
    return _CSS, _HELPCARDS


def _render_card(term, css, helpcards):
    if term in helpcards:
        return '<style>%s</style>%s' % (css, helpcards[term])
    return '''
    <style>{style}</style>

    <body>
        <h1>{term}</h1>
        <p class="summary">
        No popup help available for "{term}".
        </p>
        <p>Search online:
            <a href="https://cse.google.com/cse?cx=001106583893786776783%3A4dnyszriw9c&amp;q={term}">Docs</a> |
            <a href="https://www.google.com/search?q=site%3Asidefx.com+OR+site%3Aodforce.net+{term}">Community</a> |
            <a href="https://www.google.com/search?q={term}">Internet</a>
        </p>
    </body>
    '''.format(term=term, style=css)


class HscriptHelpcardCommand(sublime_plugin.TextCommand):
    '''Show documentation for function under cursor.'''

    def is_enabled(self):
        return self.view.score_selector(self.view.sel()[0].a, 'source.hscript') > 0

    def run(self, edit):
        css, helpcards = _load_resources()
        first_sel = self.view.sel()[0].a
        word = self.view.substr(self.view.word(first_sel))

        def on_navigate(href):
            prefix = 'https://www.sidefx.com/docs/houdini/expressions/'
            if href.startswith(prefix):
                target = href[len(prefix):].split('#', 1)[0]
                if target.endswith('.html'):
                    target = target[:-5]
                if target in helpcards and target != word:
                    self.view.update_popup(_render_card(target, css, helpcards))
                    return
            webbrowser.open(href)

        s = sublime.load_settings('HScript.sublime-settings')
        self.view.show_popup(
            _render_card(word, css, helpcards),
            on_navigate=on_navigate,
            max_width=s.get('popup_max_width'),
            max_height=s.get('popup_max_height'),
        )
