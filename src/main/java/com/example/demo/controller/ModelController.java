package com.example.demo.controller;

import com.example.demo.dto.*;
import com.example.demo.dto.Views.*;
import com.example.demo.service.ModelService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.*;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping({"/models", "/v2/models"})
public class ModelController {
    private final ModelService service;

    public ModelController(ModelService service) { this.service = service; }

    @GetMapping
    public PageResponse<ModelView> list(Browse options, @RequestParam(required = false) String framework,
            @RequestParam(required = false) UUID owner, HttpServletRequest request) {
        var result = service.list(options, framework, owner).map(Views::model);
        return PageResponse.of(result, options, request);
    }

    @GetMapping("/{id}")
    public ModelView get(@PathVariable UUID id) { return Views.model(service.find(id)); }

    @PostMapping
    public ResponseEntity<ModelView> create(@Valid @RequestBody ModelInput request) {
        var body = Views.model(service.create(request));
        return ResponseEntity.created(URI.create("/v2/models/" + body.id())).body(body);
    }

    @PatchMapping("/{id}")
    public ModelView update(@PathVariable UUID id, @Valid @RequestBody ModelUpdate request) {
        return Views.model(service.update(id, request));
    }

    @DeleteMapping("/{id}")
    public Deleted delete(@PathVariable UUID id) {
        return new Deleted(service.delete(id), List.of(Link.get("collection", "/v2/models")));
    }
}
