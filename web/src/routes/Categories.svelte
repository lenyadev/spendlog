<script lang="ts">
  import { listCategories } from "$lib/api/categories";
  listCategories().then(console.log);
</script>
<h1>Categories</h1>