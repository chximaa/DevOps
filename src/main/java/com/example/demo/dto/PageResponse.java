package com.example.demo.dto;

import jakarta.servlet.http.HttpServletRequest;
import java.util.*;
import org.springframework.data.domain.Page;
import org.springframework.web.util.UriComponentsBuilder;

public record PageResponse<T>(List<T> data, long total, int page, int limit, int offset, List<Link> links) {
    public static <T> PageResponse<T> of(Page<T> result, Browse options, HttpServletRequest request) {
        var links = new ArrayList<Link>();
        String path = request.getRequestURI();
        var uri = UriComponentsBuilder.fromPath(path);
        request.getParameterMap().forEach((key, values) -> uri.queryParam(key, values[0]));
        links.add(Link.get("self", uri.build().encode().toUriString()));
        links.add(new Link("create", path, "POST"));
        boolean byOffset = request.getParameter("offset") != null;
        String key = byOffset ? "offset" : "page";
        int start = byOffset ? options.offset() : options.page();
        int step = byOffset ? options.limit() : 1;
        if (options.offset() > 0)
            links.add(Link.get("prev", uri.replaceQueryParam(key, Math.max(0, start - step)).build().encode().toUriString()));
        if ((long) options.offset() + options.limit() < result.getTotalElements())
            links.add(Link.get("next", uri.replaceQueryParam(key, start + step).build().encode().toUriString()));
        return new PageResponse<>(result.getContent(), result.getTotalElements(), options.page(),
                options.limit(), options.offset(), links);
    }
}
