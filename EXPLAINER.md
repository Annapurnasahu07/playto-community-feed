# Playto Engineering Challenge – Explainer

## 1. The Tree (Nested Comments)

### How comments are modeled
I used an adjacency-list model for comments.  
Each comment has a `parent` field that references another comment.

- `parent = NULL` → top-level comment
- `parent != NULL` → reply to another comment

This allows unlimited nesting like Reddit.

### How comments are fetched efficiently
To avoid the N+1 query problem, I fetch all comments for a post in a single query:

```python
Comment.objects.filter(post=post).select_related("author")
