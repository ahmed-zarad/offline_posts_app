import 'package:flutter/foundation.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../models/post_model.dart';

class FavoritesService {
  // Already opened in main.dart, so reading from it is synchronous.
  Box<Post> get _box => Hive.box<Post>('favoritesBox');

  // Lets the screens rebuild whenever the favorites change.
  ValueListenable<Box<Post>> get listenable => _box.listenable();

  // Adds the post if it is not a favorite, removes it if it is.
  Future<void> toggleFavorite(Post post) async {
    if (isFavorite(post.id)) {
      await _box.delete(post.id);
    } else {
      // A HiveObject can only live in one box, so we save a copy.
      final copy = Post(
        id: post.id,
        title: post.title,
        body: post.body,
        userId: post.userId,
      );
      await _box.put(post.id, copy);
    }
  }

  bool isFavorite(int id) => _box.containsKey(id);

  List<Post> getFavorites() => _box.values.toList();
}
