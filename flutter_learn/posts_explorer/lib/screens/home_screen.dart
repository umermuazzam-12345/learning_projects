import 'package:flutter/material.dart';

import '../models/post.dart';
import '../services/api_service.dart';
import '../state/favorites_store.dart';
import 'favorites_screen.dart';
import 'posts_list_screen.dart';

class HomeScreen extends StatefulWidget {
  final ApiService api;
  final FavoritesStore favorites;

  const HomeScreen({
    super.key,
    required this.api,
    required this.favorites,
  });

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _tabIndex = 0;

  List<Post>? _posts;
  Object? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final posts = await widget.api.fetchPosts();
      if (!mounted) return;
      setState(() {
        _posts = posts;
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e;
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final body = switch (_tabIndex) {
      0 => PostsListScreen(
          posts: _posts,
          loading: _loading,
          error: _error,
          favorites: widget.favorites,
          onRefresh: _load,
        ),
      _ => FavoritesScreen(
          posts: _posts ?? const <Post>[],
          favorites: widget.favorites,
        ),
    };

    return Scaffold(
      appBar: AppBar(
        title: Text(_tabIndex == 0 ? 'Posts Explorer' : 'Favorites'),
      ),
      body: body,
      bottomNavigationBar: AnimatedBuilder(
        animation: widget.favorites,
        builder: (_, __) => NavigationBar(
          selectedIndex: _tabIndex,
          onDestinationSelected: (i) => setState(() => _tabIndex = i),
          destinations: [
            const NavigationDestination(
              icon: Icon(Icons.article_outlined),
              selectedIcon: Icon(Icons.article),
              label: 'Posts',
            ),
            NavigationDestination(
              icon: const Icon(Icons.favorite_border),
              selectedIcon: const Icon(Icons.favorite),
              label: 'Favorites${widget.favorites.count > 0 ? ' (${widget.favorites.count})' : ''}',
            ),
          ],
        ),
      ),
    );
  }
}
