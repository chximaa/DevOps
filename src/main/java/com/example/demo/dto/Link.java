package com.example.demo.dto;

public record Link(String rel, String href, String method) {
    public static Link get(String rel, String href) {
        return new Link(rel, href, "GET");
    }
}
