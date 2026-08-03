# Lesson 6 — Async & HTTP

Calling REST APIs from Flutter is the same shape as `fetch` in a React app: async function, parse JSON, render. Differences are around how you bind a `Future` to a widget.

## Add the http package

`pubspec.yaml`:
```yaml
dependencies:
  http: ^1.2.0
```

```bash
flutter pub get
```

For anything beyond basics (interceptors, retries, multipart) people switch to `dio` — same vibe as `axios`.

## A simple GET

```dart
import 'dart:convert';
import 'package:http/http.dart' as http;

class Post {
  final int id;
  final String title;
  Post({required this.id, required this.title});

  factory Post.fromJson(Map<String, dynamic> json) =>
      Post(id: json['id'], title: json['title']);
}

Future<List<Post>> fetchPosts() async {
  final res = await http.get(Uri.parse('https://jsonplaceholder.typicode.com/posts'));
  if (res.statusCode != 200) {
    throw Exception('Failed: ${res.statusCode}');
  }
  final List data = jsonDecode(res.body);
  return data.map((j) => Post.fromJson(j)).toList();
}
```

Note the manual `fromJson` factory. Dart has no reflection at runtime, so you either write these by hand (fine for small projects) or generate them with `json_serializable` + `build_runner`.

## Binding a Future to UI: `FutureBuilder`

The 80% solution for "fetch on screen open and render":

```dart
class PostsScreen extends StatefulWidget {
  const PostsScreen({super.key});
  @override
  State<PostsScreen> createState() => _PostsScreenState();
}

class _PostsScreenState extends State<PostsScreen> {
  late final Future<List<Post>> _future;

  @override
  void initState() {
    super.initState();
    _future = fetchPosts();      // kick off ONCE
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Posts')),
      body: FutureBuilder<List<Post>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          }
          final posts = snapshot.data!;
          return ListView.builder(
            itemCount: posts.length,
            itemBuilder: (_, i) => ListTile(title: Text(posts[i].title)),
          );
        },
      ),
    );
  }
}
```

**Critical gotcha:** start the `Future` in `initState`, not in `build`. If you call `fetchPosts()` directly in `build`, every rebuild fires a new request. (Same trap as creating a new `Promise` inside a render in React.)

## Manual approach (more control)

```dart
class _PostsScreenState extends State<PostsScreen> {
  List<Post>? _posts;
  Object? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final posts = await fetchPosts();
      if (!mounted) return;
      setState(() { _posts = posts; _loading = false; });
    } catch (e) {
      if (!mounted) return;
      setState(() { _error = e; _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    if (_error != null) return Center(child: Text('$_error'));
    return ListView.builder(
      itemCount: _posts!.length,
      itemBuilder: (_, i) => ListTile(title: Text(_posts![i].title)),
    );
  }
}
```

Use this when you need pull-to-refresh, retry buttons, or pagination.

## POST / PUT / DELETE

```dart
final res = await http.post(
  Uri.parse('$baseUrl/posts'),
  headers: {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer $token',
  },
  body: jsonEncode({'title': 'Hello', 'body': 'World'}),
);
```

## Streams (when you need them)

`Stream<T>` is for sequences over time — e.g. Firebase auth state, websocket messages, location updates. Bind to UI with `StreamBuilder` (same shape as `FutureBuilder`).

```dart
StreamBuilder<User?>(
  stream: FirebaseAuth.instance.authStateChanges(),
  builder: (context, snapshot) {
    final user = snapshot.data;
    return user == null ? const LoginScreen() : const HomeScreen();
  },
)
```

## A note on layering

In real apps, separate concerns:

```
HTTP client  (dio / http)
   │
   ▼
ApiService     ← knows endpoints, headers, parsing
   │
   ▼
Repository    ← business logic, caching, combines sources
   │
   ▼
State (Provider/Riverpod/Bloc)
   │
   ▼
Widget
```

Don't put `http.get` calls directly in widgets long-term — push them behind a service class.

**Next:** [07 — Forms & Input](07-forms-and-input.md)
