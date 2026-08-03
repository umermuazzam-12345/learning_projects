import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import '../../shared/demo_page.dart';

/// Real networking — fetch JSON from a REST API with the `http` package, parse
/// it into typed Dart objects, and render a list. Uses the free
/// JSONPlaceholder API (needs an internet connection to load).
class HttpDemo extends StatefulWidget {
  const HttpDemo({super.key});

  @override
  State<HttpDemo> createState() => _HttpDemoState();
}

class _HttpDemoState extends State<HttpDemo> {
  late Future<List<Post>> _posts;

  @override
  void initState() {
    super.initState();
    _posts = _fetchPosts();
  }

  /// GET the posts, check the status code, decode JSON, map to models.
  Future<List<Post>> _fetchPosts() async {
    final url = Uri.parse('https://jsonplaceholder.typicode.com/posts');
    final response = await http.get(url);

    if (response.statusCode != 200) {
      throw Exception('Request failed: HTTP ${response.statusCode}');
    }
    // jsonDecode returns dynamic; cast to the shape we expect, then map.
    final List<dynamic> raw = jsonDecode(response.body) as List<dynamic>;
    return raw
        .take(15)
        .map((e) => Post.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'HTTP & JSON',
      scrollable: false,
      explanation:
          'http.get fetches data; check statusCode, then jsonDecode the body '
          'and map each entry to a typed model (Post.fromJson). FutureBuilder '
          'renders loading / error / data. Pull to refresh re-runs the request. '
          'Needs an internet connection.',
      child: Expanded(
        child: FutureBuilder<List<Post>>(
          future: _posts,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return const Center(child: CircularProgressIndicator());
            }
            if (snapshot.hasError) {
              return _ErrorRetry(
                message: '${snapshot.error}',
                onRetry: () => setState(() => _posts = _fetchPosts()),
              );
            }
            final posts = snapshot.data ?? const [];
            return RefreshIndicator(
              onRefresh: () async => setState(() => _posts = _fetchPosts()),
              child: ListView.separated(
                itemCount: posts.length,
                separatorBuilder: (_, _) => const Divider(height: 1),
                itemBuilder: (context, i) {
                  final post = posts[i];
                  return ListTile(
                    leading: CircleAvatar(child: Text('${post.id}')),
                    title: Text(post.title, maxLines: 1,
                        overflow: TextOverflow.ellipsis),
                    subtitle: Text(post.body, maxLines: 2,
                        overflow: TextOverflow.ellipsis),
                  );
                },
              ),
            );
          },
        ),
      ),
    );
  }
}

/// A typed model with a JSON factory — the standard Dart deserialization
/// pattern. In bigger apps you'd generate this with json_serializable.
class Post {
  const Post({required this.id, required this.title, required this.body});

  final int id;
  final String title;
  final String body;

  factory Post.fromJson(Map<String, dynamic> json) => Post(
        id: json['id'] as int,
        title: json['title'] as String,
        body: json['body'] as String,
      );
}

class _ErrorRetry extends StatelessWidget {
  const _ErrorRetry({required this.message, required this.onRetry});
  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.wifi_off, size: 48,
              color: Theme.of(context).colorScheme.error),
          const SizedBox(height: 12),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 24),
            child: Text(message, textAlign: TextAlign.center),
          ),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: onRetry,
            icon: const Icon(Icons.refresh),
            label: const Text('Retry'),
          ),
        ],
      ),
    );
  }
}
