import config
from util import msx


class Category:

    BLACKLIST = ['4k']

    ICONS = {
        'movie': 'movie', 'serial': 'tv', 'tvshow': 'live_tv', 'concert': 'audiotrack',
        'documovie': 'description', 'docuserial': 'description', '3d': '3d_rotation', '4k': 'hq'
    }

    STATIC_CATEGORIES = [
        lambda: {'id': 'home', 'title': 'Главная', 'icon': 'home', 'path': '/msx/home', 'params': {'page': '{PAGE}'}, 'interaction': f'{config.MSX_HOST}/paging.html'},
        lambda: {'id': 'new', 'title': 'Новинки', 'icon': 'new-releases', 'path': '/msx/category', 'params': {'sort': 'created-', 'page': '{PAGE}'}, 'interaction': f'{config.MSX_HOST}/paging.html'},
        lambda: {'id': 'toons', 'title': 'Мультфильмы', 'icon': 'toys', 'path': '/msx/category', 'params': {'genre': '23', 'page': '{PAGE}'}, 'interaction': f'{config.MSX_HOST}/paging.html'},
        lambda: {'id': 'anime', 'title': 'Аниме', 'icon': 'animation', 'path': '/msx/category', 'params': {'genre': '25', 'page': '{PAGE}'}, 'interaction': f'{config.MSX_HOST}/paging.html'},
        lambda: {'id': 'collections', 'title': 'Подборки', 'icon': 'video_library', 'path': '/msx/collections', 'params': {'page': '{PAGE}'}, 'interaction': f'{config.MSX_HOST}/paging.html'},
        lambda: {'id': 'sport', 'title': 'Спорт', 'icon': 'directions_run', 'path': '/msx/tv'},
        lambda: {'id': 'search', 'title': 'Поиск', 'icon': 'search', 'path': '/msx/search_filters'},
        lambda: {'id': 'bookmarks', 'title': 'Закладки', 'icon': 'bookmark', 'path': '/msx/bookmarks'},
        lambda: {'id': 'history', 'title': 'История', 'icon': 'history', 'path': '/msx/history', 'params': {'page': '{PAGE}'}, 'interaction': f'{config.MSX_HOST}/paging.html'},
        lambda: {'id': 'watching', 'title': 'Я смотрю', 'icon': 'tv', 'path': '/msx/watching', 'params': {'page': '{PAGE}'}, 'interaction': f'{config.MSX_HOST}/paging.html'},
        lambda: {'id': 'settings', 'title': 'Настройки', 'icon': 'settings', 'path': '/msx/settings/screen'}
    ]

    def __init__(self, data, blacklisted : bool = False):
        self.id = data.get('id')
        self.title = data.get('title')
        self.blacklisted = self.id in Category.BLACKLIST or blacklisted
        self.ignored = self.id in Category.BLACKLIST

        self.path = data.get('path')
        self.icon = data.get('icon')
        if not self.icon:
            self.icon = Category.ICONS.get(self.id)
        self.params = {}
        self.interaction = None
        self.options = None

        if self.path is None:
            # Built-in category
            self.path = '/msx/category'
            self.params = {'category': self.id, 'page': '{PAGE}'}
            self.interaction = f'{config.MSX_HOST}/paging.html'
        else:
            # Custom category
            self.params = data.get('params', {})
            self.interaction = data.get('interaction')
            self.options = data.get('options')

    def to_msx(self):
        entry = {
            "type": "default",
            "label": self.title,
            "icon": self.icon,
            "data": msx.format_action(self.path, params=self.params, interaction=self.interaction, options=self.options)
        }
        if self.id == 'home':
            # open the home shelves automatically on app start / menu reload
            entry['focus'] = True
            entry['execute'] = True
        return entry

    def to_msx_settings_button(self):
        entry = {
            'id': self.id,
            "label": self.title,
            'action': msx.format_action(f'/msx/settings/toggle_menu_entry/{self.id}', module='execute')
        }
        entry.update(msx.stamp(not self.blacklisted))
        return entry

    @classmethod
    def static_categories(cls):
        return [cls(i()) for i in Category.STATIC_CATEGORIES]
