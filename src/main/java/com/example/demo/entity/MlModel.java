package com.example.demo.entity;

import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;

@Entity
public class MlModel {
    @Id @GeneratedValue(strategy = GenerationType.UUID)
    public UUID id;
    public String name;
    @Column(length = 1000)
    public String description;
    public String framework;
    public String version;
    public String artifactUrl;
    public Instant publishDate = Instant.now();
    @ManyToOne(optional = false)
    public User owner;
}
