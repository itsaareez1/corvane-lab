package example.corvane.driver;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.net.Uri;

/** Hands the stops to the navigation app. */
public class StopsProvider extends ContentProvider {
    @Override public boolean onCreate() { return true; }

    @Override public Cursor query(Uri uri, String[] cols, String where,
            String[] args, String sort) {
        return new StopsDb(getContext()).read(where);
    }

    @Override public String getType(Uri uri) { return null; }
    @Override public Uri insert(Uri uri, ContentValues v) { return null; }
    @Override public int delete(Uri uri, String w, String[] a) { return 0; }
    @Override public int update(Uri uri, ContentValues v, String w, String[] a) {
        return 0;
    }
}
