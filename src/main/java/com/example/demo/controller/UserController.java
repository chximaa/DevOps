package com.example.demo.controller;

import com.example.demo.dto.*;
import com.example.demo.dto.Views.*;
import com.example.demo.service.UserService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.*;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping({"/users", "/v2/users"})
public class UserController {
    private final UserService service;

    public UserController(UserService service) { this.service = service; }

    @GetMapping
    public PageResponse<UserPreview> list(Browse options, @RequestParam(required = false) String organization,
            @RequestParam(required = false) String title, HttpServletRequest request) {
        var result = service.list(options, organization, title).map(UserPreview::of);
        return PageResponse.of(result, options, request);
    }

    @GetMapping("/{id}")
    public UserView get(@PathVariable UUID id) { return Views.user(service.find(id)); }

    @PostMapping
    public ResponseEntity<UserView> create(@Valid @RequestBody UserCreate request) {
        var body = Views.user(service.create(request));
        return ResponseEntity.created(URI.create("/v2/users/" + body.id())).body(body);
    }

    @PatchMapping("/{id}")
    public UserView update(@PathVariable UUID id, @Valid @RequestBody UserUpdate request) {
        return Views.user(service.update(id, request));
    }

    @DeleteMapping("/{id}")
    public Deleted delete(@PathVariable UUID id) {
        return new Deleted(service.delete(id), List.of(Link.get("collection", "/v2/users")));
    }
}
