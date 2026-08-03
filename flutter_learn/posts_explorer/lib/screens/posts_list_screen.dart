import 'package:flutter/material.dart';

import '../models/post.dart';
import '../state/favorites_store.dart';
import '../widgets/post_card.dart';
import 'post_detail_screen.dart';

class PostsListScreen extends StatefulWidget {
  final List<Post>? posts;
  final bool loading;
  final Object? error;
  final FavoritesStore favorites;
  final Future<void> Function() onRefresh;

  const PostsListScreen({
    super.key,
    required this.posts,
    required this.loading,
    required this.error,
    required this.favorites,
    required this.onRefresh,
  });

  @override
  State<PostsListScreen> createState() => _PostsListScreenState();
}

class _PostsListScreenState extends State<PostsListScreen> {
  final TextEditingController _searchCtrl = TextEditingController();
  String _query = '';

  @override
  void dispose() {
    _searchCtrl.dispose();
    super.dispose();
  }

  List<Post> get _filtered {
    final all = widget.posts ?? const <Post>[];
    if (_query.isEmpty) return all;
    final q = _query.toLowerCase();
    return all
        .where((p) =>
            p.title.toLowerCase().contains(q) ||
            p.body.toLowerCase().contains(q))
        .toList();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 12, 12, 4),
          child: TextField(
            controller: _searchCtrl,
            decoration: InputDecoration(
              hintText: 'Search posts',
              prefixIcon: const Icon(Icons.search),
              suffixIcon: _query.isEmpty
                  ? null
                  : IconButton(
                      icon: const Icon(Icons.clear),
                      onPressed: () {
                        _searchCtrl.clear();
                        setState(() => _query = '');
                      },
                    ),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              isDense: true,
            ),
            onChanged: (v) => setState(() => _query = v.trim()),
          ),
        ),
        Expanded(child: _buildBody()),
      ],
    );
  }

  Widget _buildBody() {
    if (widget.loading && widget.posts == null) {
      return const Center(child: CircularProgressIndicator());
    }
    if (widget.error != null && widget.posts == null) {
      return _ErrorView(
        error: widget.error!,
        onRetry: widget.onRefresh,
      );
    }

    final posts = _filtered;
    if (posts.isEmpty) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(
            _query.isEmpty
                ? 'No posts.'
                : 'No posts match "${_searchCtrl.text}".',
            textAlign: TextAlign.center,
          ),
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: widget.onRefresh,
      child: AnimatedBuilder(
        animation: widget.favorites,
        builder: (_, __) => ListView.builder(
          physics: const AlwaysScrollableScrollPhysics(),
          itemCount: posts.length,
          itemBuilder: (_, i) {
            final post = posts[i];
            return PostCard(
              post: post,
              isFavorite: widget.favorites.contains(post.id),
              onToggleFavorite: () => widget.favorites.toggle(post.id),
              onTap: () => Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => PostDetailScreen(
                    post: post,
                    favorites: widget.favorites,
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }
}

class _ErrorView extends StatelessWidget {
  final Object error;
  final Future<void> Function() onRetry;

  const _ErrorView({required this.error, required this.onRetry});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.error_outline, size: 48),
            const SizedBox(height: 12),
            Text('$error', textAlign: TextAlign.center),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: onRetry,
              icon: const Icon(Icons.refresh),
              label: const Text('Retry'),
            ),
          ],
        ),
      ),
    );
  }
}
