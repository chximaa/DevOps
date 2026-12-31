package com.example.demo.controller;

import com.example.demo.dto.Link;
import java.util.*;
import org.springframework.context.MessageSource;
import org.springframework.web.bind.annotation.*;

@RestController
public class VersionController {
    private final MessageSource messages;

    public VersionController(MessageSource messages) { this.messages = messages; }

    public record Version(String version, String message, List<Link> links) {}

    @GetMapping({"/version", "/v2/version"})
    public Version version(Locale locale) {
        return new Version("v2", messages.getMessage("WELCOME", null, locale),
                List.of(Link.get("users", "/v2/users"), Link.get("models", "/v2/models"),
                        Link.get("documentation", "/swagger-ui.html")));
    }
}
