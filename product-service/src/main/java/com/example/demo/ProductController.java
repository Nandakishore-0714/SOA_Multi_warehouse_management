
package com.example.demo;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/products")
public class ProductController {

    @Autowired
    private ProductRepository repository;

    @GetMapping
    public List<Product> getAll() {
        return repository.findAll();
    }

    @GetMapping("/{id}")
    public Product getById(@PathVariable Long id) {
        return repository.findById(id)
                .orElseThrow(() -> new RuntimeException("Product not found"));
    }

    @PostMapping
    public Product create(@RequestBody Product product) {
        return repository.save(product);
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<String> deleteProduct(@PathVariable Long id) {

        if (!repository.existsById(id)) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body("Product not found with ID: " + id);
        }

        repository.deleteById(id);

        return ResponseEntity.ok(
                "Product deleted successfully with ID: " + id
        );
    }
    @PutMapping("/{id}")
public ResponseEntity<?> updateProduct(
        @PathVariable Long id,
        @RequestBody Product updatedProduct) {

    return repository.findById(id)
            .map(existingProduct -> {
                existingProduct.setName(updatedProduct.getName());
                existingProduct.setCategory(updatedProduct.getCategory());
                existingProduct.setSku(updatedProduct.getSku());
                existingProduct.setPrice(updatedProduct.getPrice());

                Product savedProduct = repository.save(existingProduct);

                return ResponseEntity.ok(savedProduct);
            })
            .orElseGet(() -> ResponseEntity.notFound().build());
}
}
