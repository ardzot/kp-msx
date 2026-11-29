from urllib.parse import urlencode

import config
from models.Playable import Playable
from util import msx
from util.proxy import make_proxy_url


class Episode(Playable):

    def __init__(self, data, content_id, season):
        super().__init__(data)

        self.content_id = content_id
        self.season = season

        self.n = data.get('number')
        self.title = data.get('title')

        self.watched = data.get('watched') == 1
        self.time = data.get('time')
        self.duration = data.get('duration')
        self.play_ctx = {'cid': self.content_id, 'season': self.season, 'ep': self.n}

    def progress(self):
        try:
            if self.time and self.duration and 0 < self.time < self.duration:
                return round(min(self.time / self.duration, 0.99), 2)
        except Exception:
            pass
        return None

    def menu_title(self):
        result = f'{self.n}. {self.title}'
        return result

    def player_title(self):
        return f'[S{self.season}/E{self.n}] {self.title}'

    def trigger_ready(self):
        params = {
            'content_id': self.content_id,
            'season': self.season,
            'episode': self.n
        }
        return msx.format_action('/msx/play', params=params, module='execute')

    def resume_key(self):
        return str(self.content_id) + ' ' + self.player_title()
