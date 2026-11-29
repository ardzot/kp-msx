from urllib.parse import urlencode

import config
from models.SubtitleTrack import SubtitleTrack
from util import msx


class Playable:

    def __init__(self, data):
        self.title = data.get('title')
        self.files = data.get('files') or []
        self.subtitles = [SubtitleTrack(s) for s in data.get('subtitles', [])]

    def pick_video(self, device_settings: 'DeviceSettings' = None):
        """Pick the best file and stream url for this device (quality cap + protocol)."""
        if not self.files:
            return None, None
        qmax = device_settings.quality_max if device_settings is not None else config.QUALITY_MAX_ID
        protocol = device_settings.protocol if device_settings is not None else config.PROTOCOL
        pool = [f for f in self.files if (f.get('quality_id') or 0) <= qmax] or self.files
        best = sorted(pool, key=lambda x: (x.get('quality_id') or 0))[-1]
        urls = best.get('url') or {}
        url = urls.get(protocol) or urls.get('hls4') or urls.get('hls') or next(iter(urls.values()), None)
        print(f"[engine] quality={best.get('quality')} (id={best.get('quality_id')}) cap={qmax} protocol={protocol} native={getattr(device_settings, 'native_player', None)}")
        return url, best

    @property
    def video_url(self):
        url, _ = self.pick_video()
        return url

    def msx_action(self, device_settings: 'DeviceSettings' = None):
        url, _ = self.pick_video(device_settings)
        if not url:
            return "warn:Почему-то нет видео"
        if device_settings is not None and device_settings.native_player:
            return f'video:{url}'
        return msx.play_action(url, device_settings=device_settings, play_ctx=getattr(self, 'play_ctx', None))

    def msx_properties(self, device_settings: 'DeviceSettings' = None):
        props = {
            'resume:key': self.resume_key(),
            'trigger:ready': self.trigger_ready()
        }

        props.update(msx.DEFAULT_PLAY_BUTTON_PROPS)

        if device_settings is None or not device_settings.alternative_player:
            props['hlsjs:audiotrack'] = config.AUDIO_TRACK

        if device_settings is not None and device_settings.alternative_player:
            for track in self.subtitles:
                props.update({f'html5x:subtitle:{track.lang}:{track.lang.upper()}': track.url})

        return props
