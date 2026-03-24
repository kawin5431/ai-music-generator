import json
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import User, Library, Song, GenerationRequest, Favorite, DownloadRecord, ShareLink, ContentFilterResult


def json_response(data, status=200):
    return JsonResponse(data, status=status, safe=False)


@method_decorator(csrf_exempt, name='dispatch')
class UserListView(View):
    def get(self, request):
        users = list(User.objects.values('id', 'user_id', 'display_name', 'email', 'created_at'))
        return json_response(users)

    def post(self, request):
        data = json.loads(request.body)
        user = User.objects.create(
            user_id=data['user_id'],
            email=data['email'],
            display_name=data['display_name'],
        )
        Library.objects.create(user=user)
        return json_response({'id': user.id, 'user_id': user.user_id, 'display_name': user.display_name}, status=201)


@method_decorator(csrf_exempt, name='dispatch')
class UserDetailView(View):
    def get(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            return json_response({'id': user.id, 'user_id': user.user_id, 'display_name': user.display_name, 'email': user.email})
        except User.DoesNotExist:
            return json_response({'error': 'Not found'}, status=404)

    def put(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            data = json.loads(request.body)
            user.display_name = data.get('display_name', user.display_name)
            user.email = data.get('email', user.email)
            user.save()
            return json_response({'id': user.id, 'display_name': user.display_name, 'email': user.email})
        except User.DoesNotExist:
            return json_response({'error': 'Not found'}, status=404)

    def delete(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            user.delete()
            return json_response({'message': 'Deleted'})
        except User.DoesNotExist:
            return json_response({'error': 'Not found'}, status=404)


@method_decorator(csrf_exempt, name='dispatch')
class SongListView(View):
    def get(self, request):
        songs = list(Song.objects.values(
            'id', 'song_id', 'title', 'occasion', 'mood',
            'voice_style', 'audio_url', 'duration_sec', 'status', 'format', 'created_at',
            'user__display_name'
        ))
        return json_response(songs)

    def post(self, request):
        data = json.loads(request.body)
        try:
            user = User.objects.get(pk=data['user_id'])
            library = user.library
        except User.DoesNotExist:
            return json_response({'error': 'User not found'}, status=404)
        song = Song.objects.create(
            user=user,
            library=library,
            title=data['title'],
            occasion=data.get('occasion', ''),
            mood=data.get('mood', ''),
            voice_style=data.get('voice_style', ''),
            description=data.get('description', ''),
            audio_url=data.get('audio_url', ''),
            duration_sec=data.get('duration_sec', 0),
            status=data.get('status', 'QUEUED'),
            format=data.get('format', 'MP3'),
        )
        return json_response({'id': song.id, 'song_id': str(song.song_id), 'title': song.title}, status=201)


@method_decorator(csrf_exempt, name='dispatch')
class SongDetailView(View):
    def get(self, request, pk):
        try:
            s = Song.objects.get(pk=pk)
            return json_response({
                'id': s.id, 'song_id': str(s.song_id), 'title': s.title,
                'occasion': s.occasion, 'mood': s.mood, 'voice_style': s.voice_style,
                'description': s.description, 'audio_url': s.audio_url,
                'duration_sec': s.duration_sec, 'status': s.status, 'format': s.format,
            })
        except Song.DoesNotExist:
            return json_response({'error': 'Not found'}, status=404)

    def put(self, request, pk):
        try:
            s = Song.objects.get(pk=pk)
            data = json.loads(request.body)
            for field in ['title', 'occasion', 'mood', 'voice_style', 'description', 'audio_url', 'duration_sec', 'status', 'format']:
                if field in data:
                    setattr(s, field, data[field])
            s.save()
            return json_response({'id': s.id, 'title': s.title, 'status': s.status})
        except Song.DoesNotExist:
            return json_response({'error': 'Not found'}, status=404)

    def delete(self, request, pk):
        try:
            Song.objects.get(pk=pk).delete()
            return json_response({'message': 'Deleted'})
        except Song.DoesNotExist:
            return json_response({'error': 'Not found'}, status=404)


@method_decorator(csrf_exempt, name='dispatch')
class GenerationRequestListView(View):
    def get(self, request):
        reqs = list(GenerationRequest.objects.values(
            'id', 'request_id', 'status', 'created_at',
            'prompt_title', 'prompt_occasion', 'prompt_mood',
            'user__display_name'
        ))
        return json_response(reqs)

    def post(self, request):
        data = json.loads(request.body)
        try:
            user = User.objects.get(pk=data['user_id'])
        except User.DoesNotExist:
            return json_response({'error': 'User not found'}, status=404)
        req = GenerationRequest.objects.create(
            user=user,
            prompt_title=data['prompt_title'],
            prompt_occasion=data.get('prompt_occasion', ''),
            prompt_mood=data.get('prompt_mood', ''),
            prompt_voice_style=data.get('prompt_voice_style', ''),
            prompt_description=data.get('prompt_description', ''),
            status='QUEUED',
        )
        return json_response({'id': req.id, 'request_id': str(req.request_id), 'status': req.status}, status=201)


@method_decorator(csrf_exempt, name='dispatch')
class FavoriteListView(View):
    def get(self, request):
        favs = list(Favorite.objects.values('id', 'user__display_name', 'song__title', 'is_own', 'created_at'))
        return json_response(favs)

    def post(self, request):
        data = json.loads(request.body)
        try:
            user = User.objects.get(pk=data['user_id'])
            song = Song.objects.get(pk=data['song_id'])
        except (User.DoesNotExist, Song.DoesNotExist):
            return json_response({'error': 'User or Song not found'}, status=404)
        if Favorite.objects.filter(user=user, song=song).exists():
            return json_response({'error': 'Already favorited (C7)'}, status=400)
        is_own = song.user == user
        fav = Favorite.objects.create(user=user, song=song, is_own=is_own)
        return json_response({'id': fav.id, 'is_own': fav.is_own}, status=201)


@method_decorator(csrf_exempt, name='dispatch')
class FavoriteDetailView(View):
    def delete(self, request, pk):
        try:
            Favorite.objects.get(pk=pk).delete()
            return json_response({'message': 'Deleted'})
        except Favorite.DoesNotExist:
            return json_response({'error': 'Not found'}, status=404)


@method_decorator(csrf_exempt, name='dispatch')
class DownloadRecordListView(View):
    def get(self, request):
        records = list(DownloadRecord.objects.values(
            'id', 'user__display_name', 'song__title', 'format', 'success', 'error_message', 'downloaded_at'
        ))
        return json_response(records)

    def post(self, request):
        data = json.loads(request.body)
        try:
            user = User.objects.get(pk=data['user_id'])
            song = Song.objects.get(pk=data['song_id'])
        except (User.DoesNotExist, Song.DoesNotExist):
            return json_response({'error': 'User or Song not found'}, status=404)
        record = DownloadRecord.objects.create(
            user=user,
            song=song,
            format=data.get('format', 'MP3'),
            success=data.get('success', True),
            error_message=data.get('error_message', ''),
        )
        return json_response({'id': record.id, 'success': record.success}, status=201)
