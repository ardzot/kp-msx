from models.Episode import Episode
from util import msx



class Season:

    def __init__(self, data, content_id):
        self.content_id = content_id

        self.n = data.get('number')
        self.id = data.get('id')
        self.episodes = [Episode(i, content_id, self.n) for i in data.get('episodes')]

        self.watched = self._watched()

    def to_episode_pages(self, device_settings: 'DeviceSettings' = None):
        items = []
        for i, episode in enumerate(self.episodes):
            entry = {
                "id": f'ep{episode.n}',
                "label": episode.menu_title(),
                "playerLabel": episode.player_title(),
                'action': episode.msx_action(device_settings=device_settings),
                'stamp': '{ico:check}' if episode.watched else None,
                'focus': not episode.watched,
                'properties': episode.msx_properties(device_settings=device_settings),
            }
            p = episode.progress()
            if p is not None:
                entry['progress'] = p
                entry['progressColor'] = 'msx-blue'
            entry['options'] = {
                'headline': f'Сезон {self.n} · {episode.title}',
                'items': [{
                    'type': 'button',
                    'label': 'Не просмотрено' if episode.watched else 'Просмотрено',
                    'action': msx.format_action('/msx/toggle_watched', params={
                        'content_id': self.content_id, 'season': self.n, 'episode': episode.n,
                        'watched': int(episode.watched), 'row': f'ep{episode.n}'
                    }, module='execute')
                }]
            }
            items.append(entry)
        return items

    def _watched(self):
        watched = True
        for episode in self.episodes:
            watched = watched and episode.watched
        return watched