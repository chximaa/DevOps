package com.example.demo.config;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;
import org.springframework.http.*;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.LocaleResolver;
import org.springframework.web.util.ContentCachingResponseWrapper;

@Component
public class ApiFilter extends OncePerRequestFilter {
    private final LocaleResolver locales;

    public ApiFilter(LocaleResolver locales) { this.locales = locales; }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return !request.getRequestURI().substring(request.getContextPath().length()).matches("(/v2)?/(users|models|version)(/.*)?");
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        response.setHeader("X-API-Version", "2");
        response.setHeader("X-Content-Type-Options", "nosniff");
        response.setHeader("X-Frame-Options", "DENY");
        response.addHeader("Vary", "Accept, Accept-Encoding, Accept-Language, X-API-Version");
        if ("OPTIONS".equals(request.getMethod())) {
            chain.doFilter(request, response);
            return;
        }
        response.setHeader("Content-Language", locales.resolveLocale(request).getLanguage());
        String version = request.getHeader("X-API-Version");
        if (version != null && !"2".equals(version)) {
            response.setStatus(400);
            return;
        }
        boolean read = "GET".equals(request.getMethod());
        String encoding;
        try {
            encoding = read ? encoding(request.getHeader("Accept-Encoding")) : "identity";
            if (encoding == null || !acceptable(request.getHeader("Accept"))) {
                response.setStatus(406);
                return;
            }
        } catch (IllegalArgumentException e) {
            response.setStatus(400);
            return;
        }

        if (!read) {
            chain.doFilter(request, response);
            return;
        }
        var wrapper = new ContentCachingResponseWrapper(response);
        chain.doFilter(request, wrapper);
        if (response.getStatus() != 200) {
            wrapper.copyBodyToResponse();
            return;
        }
        byte[] bytes = wrapper.getContentAsByteArray();
        wrapper.resetBuffer();
        String tag = etag(bytes);
        response.setHeader("Cache-Control", "private, no-cache");
        response.setHeader("ETag", tag);
        String condition = request.getHeader("If-None-Match");
        if (condition != null && Arrays.stream(condition.split(",")).map(String::trim)
                .anyMatch(t -> t.equals("*") || t.equals(tag) || t.equals(tag.substring(2)))) {
            response.setStatus(304);
            return;
        }
        if (!encoding.equals("identity")) {
            response.setHeader("Content-Encoding", encoding);
            try (var stream = encoding.equals("gzip") ? new GZIPOutputStream(response.getOutputStream())
                    : new DeflaterOutputStream(response.getOutputStream())) {
                stream.write(bytes);
            }
        } else {
            response.setContentLength(bytes.length);
            response.getOutputStream().write(bytes);
        }
    }

    private static boolean acceptable(String header) {
        return header == null || MediaType.parseMediaTypes(header).stream().anyMatch(type ->
                type.getQualityValue() > 0 && (type.isCompatibleWith(MediaType.APPLICATION_JSON)
                        || type.isCompatibleWith(MediaType.APPLICATION_XML)));
    }

    private static String etag(byte[] body) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(body);
            return "W/\"" + HexFormat.of().formatHex(digest) + "\"";
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    static String encoding(String header) {
        if (header == null || header.isBlank()) return "identity";
        Map<String, Double> weights = new HashMap<>();
        for (var range : Locale.LanguageRange.parse(header)) {
            weights.put(range.getRange(), range.getWeight());
        }
        double wildcard = weights.getOrDefault("*", 0d);
        double gzip = weights.getOrDefault("gzip", wildcard);
        double deflate = weights.getOrDefault("deflate", wildcard);
        double identity = weights.getOrDefault("identity", weights.containsKey("*") && wildcard == 0 ? 0d : -1d);
        if (identity > Math.max(gzip, deflate)) return "identity";
        if (gzip > 0 || deflate > 0) return gzip >= deflate ? "gzip" : "deflate";
        return identity == 0 ? null : "identity";
    }
}
