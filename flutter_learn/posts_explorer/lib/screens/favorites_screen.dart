import 'package:flutter/material.dart';

import '../models/post.dart';
import '../state/favorites_store.dart';
import '../widgets/post_card.dart';
import 'post_detail_screen.dart';

class FavoritesScreen extends StatelessWidget {
  final List<Post> posts;
  final FavoritesStore favorites;

  const FavoritesScreen({
    super.key,
    required this.posts,
    required this.favorites,
  });

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: favorites,
      builder: (context, _) {
        final favPosts =
            posts.where((p) => favorites.contains(p.id)).toList();

        if (favPosts.isEmpty) {
          return const _EmptyFavorites();
        }

        return Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
              child: Row(
                children: [
                  Text(
                    '${favPosts.length} saved',
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                  const Spacer(),
                  TextButton.icon(
                    onPressed: () => _confirmClear(context),
                    icon: const Icon(Icons.delete_outline),
                    label: const Text('Clear all'),
                  ),
                ],
              ),
            ),
            Expanded(
              child: ListView.builder(
                itemCount: favPosts.length,
                itemBuilder: (_, i) {
                  final post = favPosts[i];
                  return PostCard(
                    post: post,
                    isFavorite: true,
                    onToggleFavorite: () => favorites.toggle(post.id),
                    onTap: () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => PostDetailScreen(
                          post: post,
                          favorites: favorites,
                        ),
                      ),
                    ),
                  );
                },
              ),
            ),
          ],
        );
      },
    );
  }

  Future<void> _confirmClear(BuildContext context) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Clear favorites?'),
        content: const Text('This will remove all saved posts.'),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(ctx, false),
              child: const Text('Cancel')),
          FilledButton(
              onPressed: () => Navigator.pop(ctx, true),
              child: const Text('Clear')),
        ],
      ),
    );
    if (ok == true) favorites.clear();
  }
}

class _EmptyFavorites extends StatelessWidget {
  const _EmptyFavorites();

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.favorite_border, size: 64),
            const SizedBox(height: 12),
            Text(
              'No favorites yet',
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 4),
            Text(
              'Tap the heart on any post to save it here.',
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        ),
      ),
    );
  }
}
