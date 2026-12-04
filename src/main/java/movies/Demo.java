
package movies;

import java.io.IOException;
import java.nio.file.Path;
import java.util.List;
import java.util.Scanner;

public class Demo {

    private static final Scanner scanner = new Scanner(System.in);
    private static MovieCatalogue catalogue;

    public static void main(String[] args) throws IOException {

        System.out.println("Movie Catalogue Demo");
        selectSolution();

        while (true) {

            printMenu();
            int choice = readInt("Enter your choice: ");

            switch (choice) {
                case 1 -> searchMovie();
                case 2 -> browseMovies();
                case 3 -> topRatedMovies();
                case 4 -> insertMovie();
                case 5 -> addRating();
                case 6 -> showRatingStats();
                case 7 -> System.out.println(
                    "Catalogue size: " + catalogue.size());
                case 8 -> selectSolution();
                case 0 -> {
                    System.out.println("Exiting demo.");
                    return;
                }
                default -> System.out.println("Invalid choice.");
            }
        }
    }

    private static void selectSolution() throws IOException {

        System.out.println("\nSelect an implementation:");
        System.out.println("1. HashMap + sorted ArrayList");
        System.out.println("2. HashMap + TreeMap");

        int choice = readInt("Choice: ");

        while (choice != 1 && choice != 2) {
            choice = readInt("Enter 1 or 2: ");
        }

        if (choice == 1) {
            catalogue = new Solution1();
        } else {
            catalogue = new Solution2();
        }

        System.out.println("\nLoading MovieLens dataset...");

        List<Movie> movies = DatasetReader.readMovies(
            Path.of("data/movies.csv"));

        for (Movie movie : movies) {
            catalogue.insertMovie(movie);
        }

        long ratings = DatasetReader.replayRatings(
            Path.of("data/ratings.csv"), catalogue);

        System.out.println("Movies loaded: " + catalogue.size());
        System.out.println("Rating records replayed: " + ratings);
        System.out.println("Using Solution" + choice);
    }

    private static void printMenu() {

        System.out.println("\n=============================");
        System.out.println("1. Search movie by ID");
        System.out.println("2. Browse movies by year");
        System.out.println("3. Find top-rated movies");
        System.out.println("4. Insert a movie");
        System.out.println("5. Add a rating");
        System.out.println("6. View movie rating statistics");
        System.out.println("7. View catalogue size");
        System.out.println("8. Switch implementation");
        System.out.println("0. Exit");
        System.out.println("=============================");
    }

    private static void searchMovie() {

        int id = readInt("Movie ID: ");
        Movie movie = catalogue.getById(id);

        if (movie == null) {
            System.out.println("Movie not found.");
        } else {
            printMovie(movie);
        }
    }

    private static void browseMovies() {

        int from = readInt("Starting year: ");
        int to = readInt("Ending year: ");

        List<Movie> movies = catalogue.moviesInYears(from, to);

        System.out.println("Movies found: " + movies.size());

        for (int i = 0; i < Math.min(10, movies.size()); i++) {
            printMovie(movies.get(i));
        }

        if (movies.size() > 10) {
            System.out.println("Showing the first 10 results.");
        }
    }

    private static void topRatedMovies() {

        int from = readInt("Starting year: ");
        int to = readInt("Ending year: ");
        int k = readInt("Number of movies: ");
        int minRatings = readInt("Minimum number of ratings: ");

        List<Movie> movies = catalogue.topRated(
            from, to, k, minRatings);

        if (movies.isEmpty()) {
            System.out.println("No qualifying movies found.");
        }

        for (Movie movie : movies) {
            printMovie(movie);
        }
    }

    private static void insertMovie() {

        int id = readInt("Movie ID: ");

        System.out.print("Movie title: ");
        String title = scanner.nextLine();

        int year = readInt("Release year: ");

        System.out.print("Genre: ");
        String genre = scanner.nextLine();

        boolean exists = catalogue.getById(id) != null;

        Movie movie = new Movie(
            id, title, year, List.of(genre));

        catalogue.insertMovie(movie);

        if (exists) {
            System.out.println("Existing movie updated.");
        } else {
            System.out.println("Movie added successfully.");
        }
    }

    private static void addRating() {

        int id = readInt("Movie ID: ");
        double rating = readDouble("Rating (0.5 - 5.0): ");

        if (!Double.isFinite(rating)
                || rating < 0.5 || rating > 5.0) {
            System.out.println("Invalid rating.");
            return;
        }

        if (catalogue.addRating(id, rating)) {
            System.out.println("Rating added successfully.");

            System.out.printf("New average: %.2f%n",
                catalogue.averageRating(id));

            System.out.println("Rating count: "
                + catalogue.ratingCount(id));

        } else {
            System.out.println("Movie not found.");
        }
    }

    private static void showRatingStats() {

        int id = readInt("Movie ID: ");
        Movie movie = catalogue.getById(id);

        if (movie == null) {
            System.out.println("Movie not found.");
        } else {
            printMovie(movie);
        }
    }

    private static void printMovie(Movie movie) {

        System.out.printf(
            "%d | %s (%d) | Average: %.2f | Ratings: %d%n",
            movie.id(),
            movie.title(),
            movie.year(),
            catalogue.averageRating(movie.id()),
            catalogue.ratingCount(movie.id()));
    }

    private static int readInt(String prompt) {

        while (true) {
            System.out.print(prompt);

            try {
                return Integer.parseInt(scanner.nextLine().trim());
            } catch (NumberFormatException e) {
                System.out.println("Please enter a whole number.");
            }
        }
    }

    private static double readDouble(String prompt) {

        while (true) {
            System.out.print(prompt);

            try {
                return Double.parseDouble(scanner.nextLine().trim());
            } catch (NumberFormatException e) {
                System.out.println("Please enter a number.");
            }
        }
    }
}
