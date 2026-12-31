package com.example.demo;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import java.io.ByteArrayInputStream;
import java.util.zip.*;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.ObjectMapper;

@SpringBootTest(properties = "spring.datasource.url=jdbc:h2:mem:user_api")
@AutoConfigureMockMvc
@Transactional
class RegistryTest {
    @Autowired MockMvc mvc;
    @Autowired ObjectMapper json;

    private String create(String resource, String body) throws Exception {
        var response = mvc.perform(post("/v2/" + resource).contentType("application/json").content(body))
                .andExpect(status().isCreated()).andReturn().getResponse();
        String id = json.readTree(response.getContentAsByteArray()).get("id").asString();
        assertEquals("/v2/" + resource + "/" + id, response.getHeader("Location"));
        return id;
    }

    private String owner() throws Exception {
        return create("users", """
                {"firstName":"Lina","lastName":"Atlas","email":"lina@example.org","organization":"INPT",
                 "dateOfBirth":"2000-05-12"}
                """);
    }

    @Test
    void filteredPagesAndModelLifecycle() throws Exception {
        String user = owner();
        String id = null;
        for (String name : new String[]{"Cedar","Atlas","Birch","Dune"}) {
            id = create("models", """
                    {"name":"%s","description":"Vision test","framework":"%s","owner":"%s","version":"1"}
                    """.formatted(name, name.equals("Dune") ? "sklearn" : "pytorch", user));
        }
        var page = mvc.perform(get("/v2/models?limit=2&offset=0&framework=pytorch&q=VISION&sort=name&direction=desc"))
                .andExpect(jsonPath("$.total").value(3)).andExpect(jsonPath("$.data[0].name").value("Cedar"))
                .andExpect(jsonPath("$.data[0].owner.email").doesNotExist())
                .andExpect(jsonPath("$.links[2].rel").value("next")).andReturn().getResponse();
        String next = json.readTree(page.getContentAsByteArray()).at("/links/2/href").asString();
        mvc.perform(get(next)).andExpect(jsonPath("$.total").value(3))
                .andExpect(jsonPath("$.data[0].name").value("Atlas"));
        mvc.perform(get("/models?limit=2&offset=1&sort=name&owner=" + user))
                .andExpect(jsonPath("$.data[0].name").value("Birch"));
        mvc.perform(get("/users?organization=INPT&q=lin&sort=lastName"))
                .andExpect(jsonPath("$.total").value(1));
        mvc.perform(delete("/users/" + user)).andExpect(status().isConflict());
        String path = "/models/" + id;
        mvc.perform(patch(path).contentType("application/json").content("{\"owner\":\"" + user + "\"}"))
                .andExpect(status().isBadRequest());
        mvc.perform(patch(path).contentType("application/json").content("{\"version\":\"2\"}"))
                .andExpect(jsonPath("$.version").value("2"));
        mvc.perform(delete(path)).andExpect(status().isOk());
        mvc.perform(get(path)).andExpect(status().isNotFound());
    }

    @Test
    void negotiatesVersionLanguageAndFormat() throws Exception {
        mvc.perform(get("/version").header("X-API-Version", "2").header("Accept-Language","fr")
                .accept("application/json;q=0.2,application/xml;q=0.9"))
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_XML))
                .andExpect(xpath("/Version/message").string("Registre de modèles de machine learning"));
        mvc.perform(get("/v2/version").accept("application/xml;q=0.1,application/json;q=0.8"))
                .andExpect(jsonPath("$.version").value("v2")).andExpect(header().string("X-API-Version","2"));
        mvc.perform(get("/v2/models").header("X-API-Version","1")).andExpect(status().isBadRequest());
        mvc.perform(get("/models").accept("text/plain")).andExpect(status().isNotAcceptable());
        mvc.perform(get("/models").accept("application/json;q=0")).andExpect(status().isNotAcceptable());
        String path = "/users/" + owner();
        mvc.perform(get(path).header("Accept-Language","fr-FR"))
                .andExpect(jsonPath("$.dateOfBirthDisplay").value("12 mai 2000"));
        mvc.perform(get(path).header("Accept-Language","en"))
                .andExpect(jsonPath("$.dateOfBirthDisplay").value("May 12, 2000"));
    }

    @Test
    void rejectsBadQueries() throws Exception {
        for (String query : new String[]{"page=2&offset=0", "limit=abc", "sort=email", "direction=up",
                "offset=-1", "limit=101", "page=2147483647"}) {
            mvc.perform(get("/users?" + query).header("Accept-Language", "fr"))
                    .andExpect(status().isBadRequest()).andExpect(jsonPath("$.error").value("PARAMS_NOT_VALID"))
                    .andExpect(jsonPath("$.message").value("Paramètres de requête invalides."));
        }
    }

    @Test
    void privateCacheRevalidatesAfterWrite() throws Exception {
        var page = mvc.perform(get("/users")).andExpect(header().string("Cache-Control","private, no-cache"))
                .andExpect(header().exists("Vary")).andReturn().getResponse();
        String tag = page.getHeader("ETag");
        assertNotNull(tag);
        mvc.perform(get("/users").header("If-None-Match",tag))
                .andExpect(status().isNotModified()).andExpect(content().bytes(new byte[0]));
        owner();
        var updated = mvc.perform(get("/users").header("If-None-Match",tag))
                .andExpect(status().isOk()).andReturn().getResponse();
        assertNotEquals(tag, updated.getHeader("ETag"));
    }

    @Test
    void compressionRoundTrip() throws Exception {
        byte[] plain = mvc.perform(get("/version")).andReturn().getResponse().getContentAsByteArray();
        for (String coding : new String[]{"gzip","deflate"}) {
            var result = mvc.perform(get("/version").header("Accept-Encoding",
                    coding.equals("gzip") ? "gzip;q=1,deflate;q=0.2" : "gzip;q=0,deflate;q=0.7"))
                    .andExpect(header().string("Content-Encoding",coding)).andReturn().getResponse();
            var bytes = new ByteArrayInputStream(result.getContentAsByteArray());
            try (var stream = coding.equals("gzip") ? new GZIPInputStream(bytes) : new InflaterInputStream(bytes)) {
                assertArrayEquals(plain, stream.readAllBytes());
            }
        }
        mvc.perform(get("/version").header("Accept-Encoding","*;q=0")).andExpect(status().isNotAcceptable());
        mvc.perform(get("/version").header("Accept-Encoding","identity;q=1,gzip;q=0.4"))
                .andExpect(header().doesNotExist("Content-Encoding"));
    }

    @Test
    void corsPreflight() throws Exception {
        String allowed = "http://localhost:5173";
        mvc.perform(options("/models").header("Origin",allowed).header("Access-Control-Request-Method","PATCH"))
                .andExpect(status().isOk()).andExpect(header().string("Access-Control-Allow-Origin",allowed));
        mvc.perform(options("/models").header("Origin","https://example.org")
                .header("Access-Control-Request-Method","PATCH")).andExpect(status().isForbidden());
    }

    @Test
    void graphqlReadsRestData() throws Exception {
        owner();
        var result = mvc.perform(post("/graphql").contentType("application/json").content("""
                {"query":"{ users { content { firstName models { totalElements } } } }"}
                """)).andReturn();
        if (result.getRequest().isAsyncStarted()) result = mvc.perform(asyncDispatch(result)).andReturn();
        jsonPath("$.data.users.content[0].firstName").value("Lina").match(result);
    }
}
